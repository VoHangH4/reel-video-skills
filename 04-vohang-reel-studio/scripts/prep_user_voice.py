#!/usr/bin/env python3
"""Studio-grade processor for Võ Hằng's own recorded voice (.m4a, .mp3, .wav, .ogg, .mp4):
1. Cleans room hum/noise, levels dynamics, normalizes to -16 LUFS 48kHz stereo WAV.
2. Optionally trims overly long dead pauses (--trim-silence).
3. Aligns word-level & sentence-level timestamps via faster-whisper (NumPy 16kHz input, PyAV-free)
   so screen steps and active single-line subtitles lock tightly to Võ Hằng's natural voice pacing.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path


def probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return float(out)


def build_audio_filter_chain(trim_silence: bool = False) -> str:
    filters = [
        "highpass=f=85",
        "afftdn=nf=-25",
        "acompressor=threshold=-20dB:ratio=2.5:attack=15:release=180",
        "loudnorm=I=-16:TP=-1.5:LRA=9",
    ]
    if trim_silence:
        # Trim leading silence and compress mid-recording pauses longer than 0.8s
        filters.insert(
            0,
            "silenceremove=start_periods=1:start_duration=0.05:start_threshold=-42dB:"
            "stop_periods=-1:stop_duration=0.80:stop_threshold=-42dB",
        )
    else:
        filters.insert(
            0,
            "silenceremove=start_periods=1:start_duration=0.05:start_threshold=-45dB",
        )
    return ",".join(filters)


def clean_user_voice(input_audio: Path, output_wav: Path, trim_silence: bool = False) -> float:
    output_wav.parent.mkdir(parents=True, exist_ok=True)
    output_wav.unlink(missing_ok=True)
    af = build_audio_filter_chain(trim_silence=trim_silence)
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-i",
            str(input_audio),
            "-vn",
            "-af",
            af,
            "-ar",
            "48000",
            "-ac",
            "2",
            "-c:a",
            "pcm_s16le",
            str(output_wav),
        ],
        check=True,
    )
    return probe_duration(output_wav)


def group_words_into_sentences(words: list[dict], pause_threshold: float = 0.45) -> list[dict]:
    sentences: list[dict] = []
    cur_words: list[dict] = []
    for i, w in enumerate(words):
        cur_words.append(w)
        nxt_gap = (words[i + 1]["start"] - w["end"]) if i + 1 < len(words) else 9.0
        txt_w = str(w["word"]).strip()
        if txt_w.endswith((".", "!", "?")) or nxt_gap >= pause_threshold or len(cur_words) >= 18:
            sentences.append(
                {
                    "start": round(cur_words[0]["start"], 3),
                    "end": round(cur_words[-1]["end"], 3),
                    "duration": round(max(0.5, cur_words[-1]["end"] - cur_words[0]["start"]), 3),
                    "gap_after": round(min(9.0, max(0.0, nxt_gap)), 3),
                    "text": " ".join(x["word"].strip() for x in cur_words),
                }
            )
            cur_words = []
    if cur_words:
        sentences.append(
            {
                "start": round(cur_words[0]["start"], 3),
                "end": round(cur_words[-1]["end"], 3),
                "duration": round(max(0.5, cur_words[-1]["end"] - cur_words[0]["start"]), 3),
                "gap_after": 0.0,
                "text": " ".join(x["word"].strip() for x in cur_words),
            }
        )
    return sentences


def align_user_voice(clean_wav: Path, model_size: str = "base") -> dict:
    import numpy as np
    from faster_whisper import WhisperModel

    raw_16k = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(clean_wav),
            "-f",
            "s16le",
            "-acodec",
            "pcm_s16le",
            "-ar",
            "16000",
            "-ac",
            "1",
            "-",
        ]
    )
    audio_np = np.frombuffer(raw_16k, dtype=np.int16).astype(np.float32) / 32768.0
    dur = round(len(audio_np) / 16000.0, 3)

    wm = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments, _ = wm.transcribe(audio_np, language="vi", word_timestamps=True)
    words = []
    for seg in segments:
        for w in (seg.words or []):
            words.append({"word": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)})

    sentences = group_words_into_sentences(words)
    return {
        "source_wav": str(clean_wav),
        "duration_sec": dur,
        "word_count": len(words),
        "sentences": sentences,
        "words": words,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Clean Võ Hằng's voice recording and align word/sentence timestamps.")
    ap.add_argument("--input", required=True, help="Path to raw voice recording (.m4a, .mp3, .wav, .ogg, .mp4)")
    ap.add_argument("--project", required=True, help="Target video project directory")
    ap.add_argument("--trim-silence", action="store_true", help="Compress long dead pauses (>0.8s)")
    ap.add_argument("--whisper-model", default="base", help="Whisper model size (default: base)")
    ap.add_argument("--skip-whisper", action="store_true", help="Clean audio only without Whisper alignment")
    args = ap.parse_args()

    in_path = Path(args.input).resolve()
    if not in_path.exists():
        print(f"ERROR: Input audio not found: {in_path}", file=sys.stderr)
        return 2

    proj_dir = Path(args.project).resolve()
    audio_dir = proj_dir / "assets" / "audio"
    clean_wav = audio_dir / "voice_vohang_clean.wav"

    print(f"[VOICE] Cleaning & normalizing {in_path.name} -> {clean_wav} ...")
    dur = clean_user_voice(in_path, clean_wav, trim_silence=args.trim_silence)
    print(f"[VOICE OK] {clean_wav} ({dur:.2f}s, -16 LUFS, 48kHz stereo)")

    if not args.skip_whisper:
        print(f"[WHISPER] Aligning Vietnamese word timestamps (model={args.whisper_model}) ...")
        timeline = align_user_voice(clean_wav, model_size=args.whisper_model)
        tl_path = audio_dir / "_user_voice_timeline.json"
        tl_path.unlink(missing_ok=True)
        tl_path.write_text(json.dumps(timeline, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[ALIGN OK] {timeline['word_count']} words, {len(timeline['sentences'])} sentences -> {tl_path}")
        for idx, s in enumerate(timeline["sentences"], start=1):
            print(f"  {idx:02d}. [{s['start']:6.2f} -> {s['end']:6.2f}] (gap={s['gap_after']:.2f}s) {s['text']}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
