#!/usr/bin/env python3
"""Zero-token Whisper speech segmentation, retake filter, and draft storyboard generator.

1. Decodes raw video audio to 16kHz PCM WAV via FFmpeg and reads via stdlib `wave`
   (avoids PyAV metadata_errors bug on Windows Python 3.12).
2. Runs `faster-whisper` with `word_timestamps=True` once on raw audio.
3. Splits utterances on natural silences, detects repeated false-start takes,
   remaps kept words to stitched timestamps, and writes a compact `storyboard.json`.
"""
import argparse
import json
import re
import subprocess
import unicodedata
import wave
from pathlib import Path

STUDIO_ROOT = Path(__file__).resolve().parent.parent


def norm_token(w: str) -> str:
    s = re.sub(r"[^\w\s]", "", str(w or "").lower()).replace("đ", "d").strip()
    nfkd = unicodedata.normalize("NFKD", s)
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch))


def extract_words_whisper(raw_video: Path, work_dir: Path, model_size: str = "small") -> list[dict]:
    probe_dir = work_dir / "probe"
    probe_dir.mkdir(parents=True, exist_ok=True)
    words_cache = probe_dir / "words.json"
    if words_cache.exists():
        return json.loads(words_cache.read_text(encoding="utf-8"))

    wav_16k = probe_dir / "speech_16k.wav"
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(raw_video),
            "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le",
            str(wav_16k), "-loglevel", "error",
        ],
        check=True,
    )

    import numpy as np
    from faster_whisper import WhisperModel

    with wave.open(str(wav_16k), "rb") as wf:
        pcm = wf.readframes(wf.getnframes())
    audio_np = np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768.0

    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments, _ = model.transcribe(audio_np, language="vi", word_timestamps=True, vad_filter=True)

    words: list[dict] = []
    for seg in segments:
        for w in seg.words or []:
            txt = str(w.word or "").strip()
            if txt:
                words.append({"w": txt, "s": round(float(w.start), 3), "e": round(float(w.end), 3)})

    words_cache.write_text(json.dumps(words, ensure_ascii=False, indent=2), encoding="utf-8")
    return words


def segment_and_detect_retakes(words: list[dict], pause_sec: float = 0.48) -> tuple[list[dict], list[dict]]:
    if not words:
        return [], []

    utterances: list[list[dict]] = [[words[0]]]
    for w in words[1:]:
        gap = float(w["s"]) - float(utterances[-1][-1]["e"])
        if gap >= pause_sec:
            utterances.append([w])
        else:
            utterances[-1].append(w)

    raw_utts = []
    for idx, uw in enumerate(utterances, start=1):
        txt = " ".join(x["w"] for x in uw).strip()
        toks = [norm_token(x["w"]) for x in uw if norm_token(x["w"])]
        raw_utts.append(
            {
                "utt_id": f"u{idx:02d}",
                "raw_start": round(float(uw[0]["s"]), 3),
                "raw_end": round(float(uw[-1]["e"]), 3),
                "transcript": txt,
                "tokens": toks,
            }
        )

    kept: list[dict] = []
    cuts: list[dict] = []

    n = len(raw_utts)
    for i, cur in enumerate(raw_utts):
        toks_i = cur["tokens"]
        dur_i = cur["raw_end"] - cur["raw_start"]
        drop_reason = ""

        # Check if any of the next 3 utterances starts with the same 2+ word prefix (false start retake)
        prefix_len = min(3, len(toks_i))
        if prefix_len >= 2:
            prefix_i = toks_i[:prefix_len]
            for j in range(i + 1, min(n, i + 4)):
                toks_j = raw_utts[j]["tokens"]
                if len(toks_j) >= len(toks_i) and toks_j[:prefix_len] == prefix_i:
                    drop_reason = f'Nói nháp / lặp đầu câu của đoạn {raw_utts[j]["utt_id"]}'
                    break

        # Also drop tiny 1-2 word aborted fragments followed by a long pause (>1.2s)
        if not drop_reason and len(toks_i) <= 2 and dur_i < 0.9 and i + 1 < n:
            gap_next = raw_utts[i + 1]["raw_start"] - cur["raw_end"]
            if gap_next >= 1.2:
                drop_reason = "Câu mở dở dang ngắn trước khoảng nghỉ dài"

        entry = {
            "seg_id": cur["utt_id"],
            "raw_start": cur["raw_start"],
            "raw_end": cur["raw_end"],
            "duration": round(dur_i, 3),
            "transcript": cur["transcript"],
        }
        if drop_reason:
            entry["reason"] = drop_reason
            cuts.append(entry)
        else:
            kept.append(entry)

    return kept, cuts


def remap_words_to_stitched(words: list[dict], keep_segments: list[dict]) -> list[dict]:
    remapped: list[dict] = []
    cursor = 0.0
    for seg in keep_segments:
        rs = float(seg["raw_start"])
        re_ = float(seg["raw_end"])
        for w in words:
            ws = float(w["s"])
            we = float(w["e"])
            mid = 0.5 * (ws + we)
            if rs - 0.05 <= mid <= re_ + 0.05:
                ns = max(0.0, ws - rs) + cursor
                ne = min(re_ - rs, max(ns - cursor + 0.04, we - rs)) + cursor
                remapped.append({"w": w["w"], "s": round(ns, 3), "e": round(ne, 3)})
        cursor += re_ - rs
    return remapped


def chunk_subtitles(stitched_words: list[dict], max_words: int = 8) -> list[dict]:
    if not stitched_words:
        return []

    groups: list[list[dict]] = []
    buf: list[dict] = []
    for w in stitched_words:
        if buf and (len(buf) >= max_words or (float(w["s"]) - float(buf[-1]["e"]) >= 0.42)):
            groups.append(buf)
            buf = [w]
        else:
            buf.append(w)
    if buf:
        # Merge trailing 1-2 word orphan into previous cue (Run By Linh rule)
        if len(buf) <= 2 and groups:
            groups[-1].extend(buf)
        else:
            groups.append(buf)

    cues: list[dict] = []
    for idx, g in enumerate(groups, start=1):
        toks = [x["w"] for x in g]
        n = len(toks)
        # Highlight last 2-3 meaningful words as visual anchor keyword
        kw_len = min(3, max(1, n // 3 + 1))
        kw_start = max(0, n - kw_len)
        pre = " ".join(toks[:kw_start])
        kw = " ".join(toks[kw_start : kw_start + kw_len])
        post = " ".join(toks[kw_start + kw_len :])
        cues.append(
            {
                "id": f"c{idx:02d}",
                "start": round(float(g[0]["s"]), 3),
                "end": round(float(g[-1]["e"]), 3),
                "pre": (pre + " ") if pre else "",
                "kw": kw,
                "post": (" " + post) if post else "",
            }
        )
    return cues


def build_draft_storyboard(
    raw_video: Path,
    project_dir: Path,
    mode: str = "tool_walkthrough_pip",
    title: str = "Video Hướng Dẫn Võ Hằng · Mẹ Xanh Lá",
    filter_preset: str = "01_Moc_Sang_Am_Nhanh",
) -> Path:
    project_dir.mkdir(parents=True, exist_ok=True)
    words = extract_words_whisper(raw_video, project_dir)
    kept, cuts = segment_and_detect_retakes(words)
    remapped = remap_words_to_stitched(words, kept)
    cues = chunk_subtitles(remapped)

    total_dur = round(sum(s["raw_end"] - s["raw_start"] for s in kept), 3)
    default_layout = "pip_left" if mode == "tool_walkthrough_pip" else "bottom_card"

    scenes = []
    cur_t = 0.0
    for idx, seg in enumerate(kept, start=1):
        sdur = round(seg["raw_end"] - seg["raw_start"], 3)
        scenes.append(
            {
                "id": f"sc{idx}",
                "start": round(cur_t, 3),
                "end": round(cur_t + sdur, 3),
                "speaker_layout": default_layout,
                "step_index": idx if mode == "tool_walkthrough_pip" else 0,
                "step_badge": f"PHẦN {idx}",
                "header_sans": title,
                "header_hand": seg["transcript"][:42] + ("..." if len(seg["transcript"]) > 42 else ""),
                "visual_type": "screen_spotlight" if mode == "tool_walkthrough_pip" else "floating_cards",
                "visual_payload": {
                    "url": "https://example.com",
                    "image": "",
                    "cards": [{"title": f"Ý chính {idx}", "desc": seg["transcript"]}],
                },
                "sfx": [{"at_sec": 0.12, "sound": "card_slide", "volume": 0.2}],
            }
        )
        cur_t += sdur

    sb = {
        "meta": {
            "slug": project_dir.name,
            "mode": mode,
            "ratio": "9:16",
            "title": title,
            "raw_video": str(raw_video),
            "total_duration": total_dur,
            "filter_preset": filter_preset,
            "bgm_drive_id": "",
            "bgm_volume_db": -22.0,
        },
        "keep_segments": kept,
        "cut_segments": cuts,
        "scenes": scenes,
        "subtitles": cues,
    }
    sb_path = project_dir / "storyboard.json"
    sb_path.write_text(json.dumps(sb, ensure_ascii=False, indent=2), encoding="utf-8")
    return sb_path


def main() -> None:
    ap = argparse.ArgumentParser(description="Generate compact draft storyboard.json from raw video.")
    ap.add_argument("--raw-video", required=True)
    ap.add_argument("--project", required=True)
    ap.add_argument("--mode", default="tool_walkthrough_pip", choices=["tool_walkthrough_pip", "storytelling_reel"])
    ap.add_argument("--title", default="Võ Hằng · Mẹ Xanh Lá")
    ap.add_argument("--filter", default="01_Moc_Sang_Am_Nhanh")
    args = ap.parse_args()

    out = build_draft_storyboard(
        raw_video=Path(args.raw_video),
        project_dir=Path(args.project),
        mode=args.mode,
        title=args.title,
        filter_preset=args.filter,
    )
    sb = json.loads(out.read_text(encoding="utf-8"))
    # Print compact token-saving summary for the Agent
    print(
        json.dumps(
            {
                "storyboard_path": str(out),
                "total_duration_sec": sb["meta"]["total_duration"],
                "kept_count": len(sb["keep_segments"]),
                "cut_count": len(sb["cut_segments"]),
                "keep_segments": sb["keep_segments"],
                "cut_segments": sb["cut_segments"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
