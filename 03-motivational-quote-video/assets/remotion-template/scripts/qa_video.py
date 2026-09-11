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
        "stream=codec_name,codec_type,width,height,r_frame_rate,sample_rate,channels:format=duration,size",
        "-of", "json", str(video),
    ])
    return json.loads(result.stdout)


def measure_volume(video: Path) -> dict[str, float]:
    result = subprocess.run([
        "ffmpeg", "-hide_banner", "-i", str(video), "-vn", "-af", "volumedetect", "-f", "null", "NUL",
    ], capture_output=True, text=True, encoding="utf-8", errors="replace")
    output = result.stderr + result.stdout
    mean = re.search(r"mean_volume:\s*(-?[\d.]+) dB", output)
    peak = re.search(r"max_volume:\s*(-?[\d.]+) dB", output)
    if not mean or not peak:
        raise RuntimeError(f"Could not measure audio volume for {video}")
    return {"mean_db": float(mean.group(1)), "peak_db": float(peak.group(1))}


def black_frames(video: Path) -> list[str]:
    result = subprocess.run([
        "ffmpeg", "-hide_banner", "-i", str(video), "-vf", "blackdetect=d=0.25:pix_th=0.08",
        "-an", "-f", "null", "NUL",
    ], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return [line.strip() for line in result.stderr.splitlines() if "black_start:" in line]


def full_decode(video: Path) -> bool:
    result = subprocess.run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(video), "-f", "null", "NUL",
    ], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return result.returncode == 0


def contact_sheet(video: Path, output: Path, vertical: bool) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    scale = "360:640" if vertical else "640:360"
    run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(video),
        "-vf", f"fps=1/5,scale={scale},tile=2x2", "-frames:v", "1", str(output),
    ])


def main() -> None:
    parser = argparse.ArgumentParser(description="Quality gate for motivational quote videos")
    parser.add_argument("--video", required=True)
    parser.add_argument("--format", required=True, choices=["9:16", "16:9"])
    parser.add_argument("--expected-duration", required=True, type=float)
    parser.add_argument("--duration-tolerance", type=float, default=0.15)
    args = parser.parse_args()

    video = Path(args.video).resolve()
    if not video.exists():
        raise FileNotFoundError(video)

    media = probe(video)
    video_stream = next(stream for stream in media["streams"] if stream["codec_type"] == "video")
    audio_stream = next(stream for stream in media["streams"] if stream["codec_type"] == "audio")
    duration = float(media["format"]["duration"])
    fps = float(Fraction(video_stream["r_frame_rate"]))
    expected_dimensions = (1080, 1920) if args.format == "9:16" else (1920, 1080)
    levels = measure_volume(video)
    black = black_frames(video)
    decode_ok = full_decode(video)

    checks = {
        "duration_matches": abs(duration - args.expected_duration) <= args.duration_tolerance,
        "dimensions_match": (video_stream.get("width"), video_stream.get("height")) == expected_dimensions,
        "fps_30": abs(fps - 30) < 0.01,
        "codec_h264_aac": video_stream["codec_name"] == "h264" and audio_stream["codec_name"] == "aac",
        "audio_peak_safe": levels["peak_db"] <= -1.0,
        "no_long_black_frames": len(black) == 0,
        "full_decode": decode_ok,
    }

    output_root = video.parent
    qa_dir = output_root / "qa"
    manifest_dir = output_root / "manifests"
    manifest_dir.mkdir(parents=True, exist_ok=True)
    sheet = qa_dir / f"{video.stem}-contact-sheet.png"
    contact_sheet(video, sheet, args.format == "9:16")

    manifest = {
        "schema_version": 1,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "video": str(video),
        "format": args.format,
        "contact_sheet": str(sheet.resolve()),
        "media": {
            "duration_seconds": duration,
            "width": video_stream.get("width"),
            "height": video_stream.get("height"),
            "fps": fps,
            "video_codec": video_stream["codec_name"],
            "audio_codec": audio_stream["codec_name"],
            "sample_rate": audio_stream.get("sample_rate"),
            "channels": audio_stream.get("channels"),
            "size_bytes": int(media["format"]["size"]),
        },
        "audio_levels": levels,
        "black_frame_events": black,
        "checks": checks,
        "manual_checks_required": [
            "watch_full_video",
            "verify_quote_and_attribution",
            "inspect_vietnamese_diacritics",
            "inspect_layer_transitions",
            "confirm_voice_music_balance",
            "confirm_media_licenses",
        ],
        "status": "automated_checks_passed" if all(checks.values()) else "failed",
    }

    manifest_path = manifest_dir / f"{video.stem}.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"manifest": str(manifest_path), "status": manifest["status"], "checks": checks}, indent=2))
    if manifest["status"] == "failed":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
