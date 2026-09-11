import argparse
import json
import re
import subprocess
from datetime import datetime, timezone
from fractions import Fraction
from pathlib import Path


def run(command: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, check=True, capture_output=True, text=True, encoding="utf-8", errors="replace")


def probe(video: Path) -> dict:
    result = run([
        "ffprobe", "-v", "error", "-show_entries",
        "stream=index,codec_name,codec_type,width,height,r_frame_rate:format=duration,size",
        "-of", "json", str(video),
    ])
    return json.loads(result.stdout)


def volume(video: Path, start: float, duration: float) -> dict[str, float]:
    result = subprocess.run([
        "ffmpeg", "-hide_banner", "-ss", str(start), "-t", str(duration),
        "-i", str(video), "-vn", "-af", "volumedetect", "-f", "null", "NUL",
    ], capture_output=True, text=True, encoding="utf-8", errors="replace")
    output = result.stderr + result.stdout
    mean = re.search(r"mean_volume:\s*(-?[\d.]+) dB", output)
    peak = re.search(r"max_volume:\s*(-?[\d.]+) dB", output)
    if not mean or not peak:
        raise RuntimeError(f"Could not measure volume for {video}")
    return {"mean_db": float(mean.group(1)), "peak_db": float(peak.group(1))}


def contact_sheet(video: Path, output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(video),
        "-vf", "fps=1/5,scale=360:640,tile=2x2", "-frames:v", "1", str(output),
    ])


def black_frames(video: Path) -> list[str]:
    result = subprocess.run([
        "ffmpeg", "-hide_banner", "-i", str(video),
        "-vf", "blackdetect=d=0.25:pix_th=0.08", "-an", "-f", "null", "NUL",
    ], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return [line.strip() for line in result.stderr.splitlines() if "black_start:" in line]


def main() -> None:
    parser = argparse.ArgumentParser(description="Quality gate for Daily Word Flashcards")
    parser.add_argument("--video", required=True)
    parser.add_argument("--word", required=True)
    parser.add_argument("--accent", required=True, choices=["US", "UK"])
    args = parser.parse_args()

    video = Path(args.video).resolve()
    if not video.exists():
        raise FileNotFoundError(video)

    media = probe(video)
    streams = media["streams"]
    video_stream = next(stream for stream in streams if stream["codec_type"] == "video")
    audio_stream = next(stream for stream in streams if stream["codec_type"] == "audio")
    duration = float(media["format"]["duration"])
    fps = float(Fraction(video_stream["r_frame_rate"]))

    levels = {
        "pre_voice_music": volume(video, 0.7, 0.3),
        "word_onset": volume(video, 1.3, 0.6),
        "music_only": volume(video, 4.2, 1.0),
        "word_voice": volume(video, 1.2, 2.2),
        "example_voice": volume(video, 9.5, 4.2),
    }
    black = black_frames(video)
    voice_margin_word = levels["word_voice"]["mean_db"] - levels["music_only"]["mean_db"]
    voice_margin_example = levels["example_voice"]["mean_db"] - levels["music_only"]["mean_db"]
    onset_margin = levels["word_onset"]["mean_db"] - levels["pre_voice_music"]["mean_db"]

    checks = {
        "duration_20_seconds": 19.95 <= duration <= 20.10,
        "vertical_1080x1920": video_stream.get("width") == 1080 and video_stream.get("height") == 1920,
        "fps_30": abs(fps - 30) < 0.01,
        "codec_h264_aac": video_stream["codec_name"] == "h264" and audio_stream["codec_name"] == "aac",
        "voice_detected_near_1_2_seconds": onset_margin >= 8,
        "word_voice_above_music": voice_margin_word >= 10,
        "example_voice_above_music": voice_margin_example >= 10,
        "audio_peak_safe": max(levels["word_voice"]["peak_db"], levels["example_voice"]["peak_db"]) <= -1,
        "no_long_black_frames": len(black) == 0,
    }

    slug = f"{args.word}-{args.accent.lower()}"
    manifest_dir = video.parents[1] / "manifests"
    qa_dir = video.parents[1] / "qa"
    manifest_dir.mkdir(parents=True, exist_ok=True)
    sheet = qa_dir / f"{slug}-contact-sheet.png"
    contact_sheet(video, sheet)

    manifest = {
        "schema_version": 1,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "word": args.word,
        "accent": args.accent,
        "composition": f"Word-{args.word}-{args.accent}",
        "video": str(video),
        "contact_sheet": str(sheet.resolve()),
        "timeline": {
            "duration_seconds": 20,
            "word_voice_start_seconds": 1.2,
            "example_voice_start_seconds": 9.5,
        },
        "media": {
            "actual_duration_seconds": duration,
            "width": video_stream.get("width"),
            "height": video_stream.get("height"),
            "fps": fps,
            "video_codec": video_stream["codec_name"],
            "audio_codec": audio_stream["codec_name"],
            "size_bytes": int(media["format"]["size"]),
        },
        "audio_levels": levels,
        "voice_margin_db": {
            "onset": round(onset_margin, 1),
            "word": round(voice_margin_word, 1),
            "example": round(voice_margin_example, 1),
        },
        "black_frame_events": black,
        "checks": checks,
        "status": "passed" if all(checks.values()) else "failed",
    }

    manifest_path = manifest_dir / f"{slug}.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"video": str(video), "manifest": str(manifest_path), "status": manifest["status"], "checks": checks}, indent=2))
    if manifest["status"] != "passed":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
