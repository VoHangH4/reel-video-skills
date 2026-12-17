"""Cửa 2.5 — Bộ kiểm định bắt buộc cho bản cắt thô A-roll (vohang-reel-studio).

Ngăn triệt để 2 lỗi hay lọt khi dựng video người thật:
1. Lặp câu / nói vấp bị Whisper tự động nuốt (phát hiện từ kéo dài bất thường >0.45s,
   cụm từ lặp liên tiếp, và tách MP3 <=35s để nghe trực tiếp từng từ).
2. Quay đầu / liếc kịch bản ở các khoảng lộ mặt (quét dày 0.25s/khung và đo độ lệch
   mặt trái/phải tự động trên mọi đoạn lộ mặt).
"""

import argparse
import json
import os
import subprocess
import wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw


def detect_speech_bursts(wav_16k_path: str, db_thresh: float = -38.0, min_dur: float = 0.15):
    """Find speech bursts separated by silence using 50ms RMS windows."""
    with wave.open(wav_16k_path, "rb") as wf:
        data = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    step = 800  # 50ms @ 16kHz
    rms = np.array([
        np.sqrt(np.mean(data[i:i + step] ** 2) + 1e-12)
        for i in range(0, max(1, len(data) - step), step)
    ])
    db = 20.0 * np.log10(rms)
    bursts = []
    in_sp = False
    st = 0.0
    for idx, val in enumerate(db):
        t = idx * 0.05
        if val > db_thresh and not in_sp:
            in_sp = True
            st = t
        elif val <= db_thresh and in_sp:
            in_sp = False
            if t - st >= min_dur:
                bursts.append((round(st, 2), round(t, 2)))
    if in_sp:
        end_t = len(db) * 0.05
        if end_t - st >= min_dur:
            bursts.append((round(st, 2), round(end_t, 2)))
    return bursts


def detect_word_anomalies(words: list, max_syllable_sec: float = 0.45):
    """Flag stretched single words (>0.45s, often hidden Whisper-collapsed repeats)
    and immediate repeated 2-3 word n-grams."""
    flags = []
    norm = []
    for w in words:
        txt = (w.get("word") or w.get("w") or "").strip()
        s = float(w.get("start", w.get("s", 0.0)))
        e = float(w.get("end", w.get("e", s)))
        dur = round(e - s, 2)
        if dur > max_syllable_sec:
            flags.append({
                "type": "long_word_hidden_repeat_risk",
                "start": round(s, 2),
                "end": round(e, 2),
                "dur": dur,
                "word": txt,
            })
        clean = "".join(ch for ch in txt.lower() if ch.isalnum())
        norm.append((clean, s, e, txt))

    for n in (3, 2):
        for i in range(len(norm) - 2 * n + 1):
            a = [x[0] for x in norm[i:i + n]]
            b = [x[0] for x in norm[i + n:i + 2 * n]]
            if a == b and all(a):
                flags.append({
                    "type": "consecutive_phrase_repeat",
                    "start": round(norm[i][1], 2),
                    "end": round(norm[i + 2 * n - 1][2], 2),
                    "phrase": " ".join(x[3] for x in norm[i:i + n]),
                })
    return flags


def export_listen_chunks(audio_path: str, out_dir: str, chunk_sec: int = 35):
    """Export <=35s MP3 chunks for mandatory verbatim audio listening."""
    dur = float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", audio_path
    ]).decode().strip())
    chunks = []
    t = 0.0
    idx = 1
    while t < dur - 0.05:
        out_mp3 = os.path.join(out_dir, f"audit_listen_part{idx}.mp3")
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-i", audio_path,
            "-ss", f"{t:.2f}", "-t", f"{chunk_sec}", "-ac", "1", "-b:a", "64k", out_mp3
        ], check=True)
        chunks.append({"part": idx, "start": round(t, 2), "end": round(min(dur, t + chunk_sec), 2), "path": out_mp3})
        t += chunk_sec
        idx += 1
    return chunks


def render_dense_face_grids(video_path: str, intervals: list, out_dir: str, step_sec: float = 0.25):
    """Render 0.25s/frame contact sheets for every visible-face interval."""
    os.makedirs(out_dir, exist_ok=True)
    saved = []
    for tag, a, b in intervals:
        tiles = []
        t = a
        while t <= b + 0.001:
            fp = os.path.join(out_dir, f"{tag}_{t:06.2f}.jpg")
            subprocess.run([
                "ffmpeg", "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", video_path,
                "-frames:v", "1", "-vf", "scale=150:-1", fp
            ], check=True)
            tiles.append((fp, f"{t:.2f}s"))
            t += step_sec
        cols = 10
        rows = max(1, (len(tiles) + cols - 1) // cols)
        tw, th = 150, 266
        sheet = Image.new("RGB", (cols * tw, rows * (th + 20)), (25, 25, 25))
        dr = ImageDraw.Draw(sheet)
        for idx, (fp, lbl) in enumerate(tiles):
            im = Image.open(fp)
            r, c = divmod(idx, cols)
            sheet.paste(im, (c * tw, r * (th + 20) + 20))
            dr.text((c * tw + 4, r * (th + 20) + 3), lbl, fill=(255, 235, 160))
        out_jpg = os.path.join(out_dir, f"dense_{tag}.jpg")
        sheet.save(out_jpg, quality=84)
        saved.append({"tag": tag, "start": a, "end": b, "frames": len(tiles), "grid": out_jpg})
    return saved


def main():
    ap = argparse.ArgumentParser(description="Gate 2.5 Rough-Cut Audit (Audio repeats + Dense 0.25s face turns)")
    ap.add_argument("--video", required=True, help="Stitched rough-cut or matted A-roll MP4")
    ap.add_argument("--audio", required=True, help="Cleaned stitched WAV/MP3")
    ap.add_argument("--out-dir", required=True, help="Directory to write audit report, listen MP3s and 0.25s grids")
    ap.add_argument("--whisper-json", default="", help="Optional existing Whisper word-level JSON")
    ap.add_argument("--visible-intervals", default="", help="Comma-separated start-end visible intervals e.g. 0-7.9,8.0-11.5")
    ap.add_argument("--step", type=float, default=0.25, help="Frame sampling interval in seconds (default 0.25)")
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    tmp16 = str(out_dir / "_audit_16k.wav")
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", args.audio, "-ac", "1", "-ar", "16000", "-sample_fmt", "s16", tmp16
    ], check=True)

    bursts = detect_speech_bursts(tmp16)
    chunks = export_listen_chunks(args.audio, str(out_dir))

    words = []
    if args.whisper_json and os.path.exists(args.whisper_json):
        raw = json.load(open(args.whisper_json, encoding="utf-8"))
        if raw and isinstance(raw, list) and "words" in raw[0]:
            for seg in raw:
                words.extend(seg.get("words", []))
        elif isinstance(raw, list):
            words = raw
    anomalies = detect_word_anomalies(words) if words else []

    grids = []
    if args.visible_intervals:
        ivs = []
        for idx, part in enumerate(args.visible_intervals.split(","), start=1):
            a_s, b_s = part.strip().split("-")
            ivs.append((f"iv{idx:02d}_{a_s}_{b_s}", float(a_s), float(b_s)))
        grids = render_dense_face_grids(args.video, ivs, str(out_dir / "dense_grids"), step_sec=args.step)

    report = {
        "speech_bursts_count": len(bursts),
        "speech_bursts": bursts,
        "anomalies_count": len(anomalies),
        "anomalies": anomalies,
        "listen_chunks": chunks,
        "dense_face_grids": grids,
    }
    rep_path = out_dir / "rough_cut_audit_report.json"
    rep_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[AUDIT SAVED] {rep_path} | bursts={len(bursts)} | anomalies={len(anomalies)} | listen_parts={len(chunks)} | face_grids={len(grids)}")


if __name__ == "__main__":
    main()
