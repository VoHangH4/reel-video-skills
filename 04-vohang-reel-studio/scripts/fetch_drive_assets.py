#!/usr/bin/env python3
"""On-Demand Google Drive asset fetcher with local cache for 04-vohang-reel-studio.

Reads storyboard.json (or explicit --ids) and downloads ONLY missing files from
Võ Hằng's `skill-video-vohang/03_Kho_Nguyen_Lieu` Drive into `output/_drive_cache/`.
"""
import argparse
import json
import re
import shutil
import subprocess
from pathlib import Path

STUDIO_ROOT = Path(__file__).resolve().parent.parent
REPO_ROOT = STUDIO_ROOT.parent
DEFAULT_CACHE_DIR = REPO_ROOT / "output" / "_drive_cache"
DEFAULT_CATALOG = STUDIO_ROOT / "resources" / "drive_catalog.json"


def safe_cache_filename(file_id: str, original_name: str) -> str:
    clean_name = re.sub(r"[^\w.\-]+", "_", str(original_name or "asset")).strip("_")
    if not clean_name:
        clean_name = "asset"
    return f"{file_id}__{clean_name}"


def parse_drive_id_from_stdout(stdout: str) -> str:
    m = re.search(r"\(ID:\s*([A-Za-z0-9_-]+)\)", str(stdout or ""))
    return m.group(1) if m else ""


def ensure_cached(
    file_id: str,
    cache_dir: Path,
    catalog_map: dict[str, dict],
    downloader=None,
) -> Path:
    cache_dir.mkdir(parents=True, exist_ok=True)
    meta = catalog_map.get(file_id, {})
    orig_name = meta.get("name") or f"{file_id}.bin"
    target = cache_dir / safe_cache_filename(file_id, orig_name)

    if target.exists() and target.stat().st_size > 0:
        return target

    # Also check if any file starting with `{file_id}__` already exists in cache
    existing = list(cache_dir.glob(f"{file_id}__*"))
    for cand in existing:
        if cand.is_file() and cand.stat().st_size > 0:
            return cand

    if downloader is not None:
        downloader(file_id, target)
    else:
        gd_bin = shutil.which("gdrive")
        rclone_bin = shutil.which("rclone")
        if gd_bin:
            subprocess.run(
                [gd_bin, "readonly", "download", file_id, "--out", str(target)],
                check=True,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
        elif rclone_bin:
            # Cross-platform VPS fallback using rclone remote `gdrive:`
            subprocess.run(
                [rclone_bin, "backend", "copyid", "gdrive:", file_id, str(target)],
                check=True,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
        else:
            raise RuntimeError("Neither 'gdrive' nor 'rclone' CLI was found on PATH.")
    return target


def collect_storyboard_drive_ids(sb: dict) -> list[str]:
    ids: list[str] = []
    meta = sb.get("meta", {})
    for k in ("bgm_drive_id", "filter_drive_id"):
        v = str(meta.get(k, "")).strip()
        if v and not v.startswith("<"):
            ids.append(v)

    for sc in sb.get("scenes", []):
        vp = sc.get("visual_payload", {}) or {}
        for k in ("broll_drive_id", "lottie_drive_id", "overlay_drive_id"):
            v = str(vp.get(k, "")).strip()
            if v and not v.startswith("<"):
                ids.append(v)
        for sfx in sc.get("sfx", []) or []:
            v = str(sfx.get("drive_id", "")).strip()
            if v and not v.startswith("<") and len(v) > 15:
                ids.append(v)

    seen = set()
    unique: list[str] = []
    for x in ids:
        if x not in seen:
            seen.add(x)
            unique.append(x)
    return unique


def main() -> None:
    ap = argparse.ArgumentParser(description="Fetch required Drive assets into local _drive_cache.")
    ap.add_argument("--storyboard", default="", help="Path to storyboard.json")
    ap.add_argument("--ids", default="", help="Comma-separated Drive file IDs")
    ap.add_argument("--cache-dir", default=str(DEFAULT_CACHE_DIR))
    ap.add_argument("--catalog", default=str(DEFAULT_CATALOG))
    args = ap.parse_args()

    cat_map: dict[str, dict] = {}
    cat_path = Path(args.catalog)
    if cat_path.exists():
        raw = json.loads(cat_path.read_text(encoding="utf-8"))
        items = raw.get("items", raw) if isinstance(raw, dict) else raw
        cat_map = {str(it["id"]): it for it in items if "id" in it}

    wanted: list[str] = []
    if args.storyboard:
        sb = json.loads(Path(args.storyboard).read_text(encoding="utf-8"))
        wanted.extend(collect_storyboard_drive_ids(sb))
    if args.ids:
        wanted.extend([x.strip() for x in args.ids.split(",") if x.strip()])

    cache_dir = Path(args.cache_dir)
    resolved: dict[str, str] = {}
    for fid in wanted:
        local_path = ensure_cached(fid, cache_dir, cat_map)
        resolved[fid] = str(local_path)

    print(json.dumps({"fetched_count": len(resolved), "paths": resolved}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
