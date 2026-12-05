#!/usr/bin/env python3
"""Bootstrap and sync Võ Hằng's independent Google Drive warehouse `skill-video-vohang/`.

Strictly isolated from `TeleGravity/`. Supports:
  1) `--bootstrap-from-brand-a`: Server-side copies all media folders from Brand A
     into `skill-video-vohang/03_Kho_Nguyen_Lieu/` with resumable progress tracking,
     uploads local preset filters into `00_Filter_Lam_Dep/`, and writes `drive_catalog.json`.
  2) `--rescan`: Re-indexes `03_Kho_Nguyen_Lieu/` whenever Võ Hằng adds/edits/removes files.
"""
import argparse
import csv
import json
import re
import shutil
import subprocess
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from fetch_drive_assets import parse_drive_id_from_stdout

STUDIO_ROOT = Path(__file__).resolve().parent.parent
REPO_ROOT = STUDIO_ROOT.parent
RES_DIR = STUDIO_ROOT / "resources"
FILTERS_DIR = RES_DIR / "filters"
CONFIG_PATH = RES_DIR / "drive_config.json"
CATALOG_PATH = RES_DIR / "drive_catalog.json"
STATE_PATH = REPO_ROOT / "output" / "_drive_clone_state.json"

# Brand A source subfolder IDs (read-only reference warehouse)
BRAND_A_SOURCES = [
    ("01_Am_Thanh_SFX", "Âm thanh", "1rpEECurOPt-vW7oC7BooO-zzoGUMdOMQ"),
    ("02_Nhac_Nen", "Nhạc nền", "19BBGBOYBobNSMJ9hejNoEZVzZnT9sgKw"),
    ("03_Hieu_Ung_Va_Lottie", "Hiệu ứng", "1NaC-dp_pSKwzbUb9njcV-QH1nhXGAc__"),
    ("04_Chuyen_Canh", "Chuyển cảnh", "1KMnU3dAJPv_kwJfQkCLtVXC3kV7Ukk0L"),
    ("05_Broll_Da_Nganh", "Source B roll", "1NrY5bixCPG6uQSGK8N0qSfI4Iqc1MnWK"),
]

FOLDER_MIME = "application/vnd.google-apps.folder"


def run_gdrive(args: list[str], retries: int = 6) -> str:
    import time
    gd_bin = shutil.which("gdrive") or "gdrive"
    last_err = ""
    for attempt in range(retries):
        time.sleep(0.22)
        proc = subprocess.run(
            [gd_bin, *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if proc.returncode == 0:
            return proc.stdout
        last_err = proc.stderr or proc.stdout
        if "RATE_LIMIT_EXCEEDED" in last_err or "Quota exceeded" in last_err or "429" in last_err:
            time.sleep(15.0 * (attempt + 1))
        else:
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"gdrive {args[:2]} failed after {retries} attempts: {last_err}")


def ls_folder(folder_id: str) -> list[dict]:
    out = run_gdrive(["readonly", "ls", folder_id, "--max", "500", "--json"])
    data = json.loads(out) if out.strip() else []
    return data if isinstance(data, list) else []


def ensure_subfolder(parent_id: str, name: str, existing_cache: list[dict] | None = None) -> str:
    items = existing_cache if existing_cache is not None else ls_folder(parent_id)
    for it in items:
        if it.get("name") == name and it.get("mimeType") == FOLDER_MIME:
            return str(it["id"])
    out = run_gdrive(["mutate", "mkdir", name, "--parent", parent_id])
    fid = parse_drive_id_from_stdout(out)
    if not fid:
        raise RuntimeError(f"Could not parse folder ID from gdrive mkdir output: {out}")
    return fid


def upload_if_missing(parent_id: str, local_file: Path, existing_items: list[dict]) -> str:
    for it in existing_items:
        if it.get("name") == local_file.name and it.get("mimeType") != FOLDER_MIME:
            return str(it["id"])
    out = run_gdrive(["mutate", "upload", str(local_file), "--parent", parent_id])
    fid = parse_drive_id_from_stdout(out)
    if not fid:
        # Fallback search in parent
        refreshed = ls_folder(parent_id)
        for it in refreshed:
            if it.get("name") == local_file.name:
                return str(it["id"])
    return fid


def load_or_init_drive_config() -> dict:
    if CONFIG_PATH.exists():
        cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        kho_id = cfg["kho_nguyen_lieu_id"]
        if not cfg.get("filter_folder_id") or not cfg.get("personal_broll_folder_id"):
            kho_items = ls_folder(kho_id)
            cfg["filter_folder_id"] = ensure_subfolder(kho_id, "00_Filter_Lam_Dep", kho_items)
            cfg["personal_broll_folder_id"] = ensure_subfolder(kho_id, "00_Broll_Ca_Nhan", kho_items)
            CONFIG_PATH.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
        return cfg

    # Discover `skill-video-vohang` at root or create if absent
    out = run_gdrive(["readonly", "search", "--name-exact", "skill-video-vohang", "--json"])
    found = json.loads(out) if out.strip() else []
    root_id = ""
    for it in found:
        if it.get("name") == "skill-video-vohang" and it.get("mimeType") == FOLDER_MIME:
            root_id = str(it["id"])
            break
    if not root_id:
        mk = run_gdrive(["mutate", "mkdir", "skill-video-vohang"])
        root_id = parse_drive_id_from_stdout(mk)

    top_items = ls_folder(root_id)
    tho_id = ensure_subfolder(root_id, "01_Video_Tho", top_items)
    tp_id = ensure_subfolder(root_id, "02_Video_Thanh_Pham", top_items)
    kho_id = ensure_subfolder(root_id, "03_Kho_Nguyen_Lieu", top_items)

    kho_items = ls_folder(kho_id)
    filter_id = ensure_subfolder(kho_id, "00_Filter_Lam_Dep", kho_items)
    broll_cn_id = ensure_subfolder(kho_id, "00_Broll_Ca_Nhan", kho_items)

    cfg = {
        "root_name": "skill-video-vohang",
        "root_folder_id": root_id,
        "video_tho_id": tho_id,
        "video_thanh_pham_id": tp_id,
        "kho_nguyen_lieu_id": kho_id,
        "filter_folder_id": filter_id,
        "personal_broll_folder_id": broll_cn_id,
        "category_folders": {},
    }
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    CONFIG_PATH.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    return cfg


def gather_copy_jobs(
    src_folder_id: str,
    dst_folder_id: str,
    category_label: str,
    rel_group: str,
    jobs: list[dict],
) -> None:
    src_items = ls_folder(src_folder_id)
    dst_items = ls_folder(dst_folder_id)
    dst_files_by_name = {
        it["name"]: str(it["id"])
        for it in dst_items
        if it.get("mimeType") != FOLDER_MIME
    }

    for it in src_items:
        iname = it["name"]
        if iname == ".DS_Store":
            continue
        if it.get("mimeType") == FOLDER_MIME:
            sub_dst_id = ensure_subfolder(dst_folder_id, iname, dst_items)
            next_group = f"{rel_group}/{iname}".strip("/")
            gather_copy_jobs(str(it["id"]), sub_dst_id, category_label, next_group, jobs)
        else:
            jobs.append(
                {
                    "src_id": str(it["id"]),
                    "name": iname,
                    "dst_parent_id": dst_folder_id,
                    "existing_dst_id": dst_files_by_name.get(iname, ""),
                    "category": category_label,
                    "group": rel_group or category_label,
                    "size_bytes": int(it.get("size") or 0),
                    "md5": str(it.get("md5Checksum") or ""),
                }
            )


def load_duration_lookup(csv_hint: Path | None) -> dict[str, float]:
    dur_map: dict[str, float] = {}
    if csv_hint and csv_hint.exists():
        with csv_hint.open("r", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                nm = str(row.get("Tên file") or "").strip()
                d_str = str(row.get("Thời lượng") or "").strip().rstrip("s")
                try:
                    dur_map[nm] = float(d_str)
                except ValueError:
                    pass
    return dur_map


def bootstrap_from_brand_a(csv_hint: Path | None, workers: int = 8) -> None:
    cfg = load_or_init_drive_config()
    kho_id = cfg["kho_nguyen_lieu_id"]
    kho_items = ls_folder(kho_id)

    # 1. Upload local preset filters into 00_Filter_Lam_Dep
    filter_id = cfg["filter_folder_id"]
    existing_filters = ls_folder(filter_id)
    filter_entries: list[dict] = []
    if FILTERS_DIR.exists():
        for fpath in sorted(FILTERS_DIR.iterdir()):
            if fpath.is_file():
                fid = upload_if_missing(filter_id, fpath, existing_filters)
                filter_entries.append(
                    {
                        "id": fid,
                        "category": "Filter làm đẹp",
                        "group": "00_Filter_Lam_Dep",
                        "name": fpath.name,
                        "duration_sec": 0.0,
                        "size_mb": round(fpath.stat().st_size / (1024 * 1024), 3),
                        "md5": "",
                        "path": f"00_Filter_Lam_Dep/{fpath.name}",
                    }
                )
    print(f"[1/3] Uploaded/verified {len(filter_entries)} filter presets in 00_Filter_Lam_Dep.")

    # 2. Mirror folder tree and gather file copy jobs
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    state: dict[str, str] = {}
    if STATE_PATH.exists():
        state = json.loads(STATE_PATH.read_text(encoding="utf-8"))

    all_jobs: list[dict] = []
    for dst_folder_name, cat_label, src_id in BRAND_A_SOURCES:
        cat_dst_id = ensure_subfolder(kho_id, dst_folder_name, kho_items)
        cfg["category_folders"][dst_folder_name] = cat_dst_id
        print(f"   Scanning folder structure: {dst_folder_name} ...")
        gather_copy_jobs(src_id, cat_dst_id, cat_label, "", all_jobs)

    CONFIG_PATH.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[2/3] Prepared {len(all_jobs)} files across 5 categories. Starting server-side cloud copy...")

    lock = threading.Lock()
    completed = 0

    def copy_one(job: dict) -> dict:
        nonlocal completed
        src_id = job["src_id"]
        new_id = job["existing_dst_id"] or state.get(src_id, "")
        if not new_id:
            out = run_gdrive(["mutate", "cp", src_id, job["name"], "--parent", job["dst_parent_id"]])
            new_id = parse_drive_id_from_stdout(out)
        with lock:
            state[src_id] = new_id
            completed += 1
            if completed % 40 == 0 or completed == len(all_jobs):
                STATE_PATH.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
                print(f"   Cloud copied {completed}/{len(all_jobs)} files...")
        return {**job, "new_id": new_id}

    results: list[dict] = []
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futs = [pool.submit(copy_one, jb) for jb in all_jobs]
        for f in as_completed(futs):
            results.append(f.result())

    dur_map = load_duration_lookup(csv_hint)
    catalog_items = list(filter_entries)
    for r in sorted(results, key=lambda x: (x["category"], x["group"], x["name"])):
        catalog_items.append(
            {
                "id": r["new_id"],
                "category": r["category"],
                "group": r["group"],
                "name": r["name"],
                "duration_sec": dur_map.get(r["name"], 0.0),
                "size_mb": round(r["size_bytes"] / (1024 * 1024), 2),
                "md5": r["md5"],
                "path": f'{r["category"]}/{r["group"]}/{r["name"]}'.replace("//", "/"),
            }
        )

    CATALOG_PATH.write_text(
        json.dumps(
            {
                "warehouse_name": "skill-video-vohang/03_Kho_Nguyen_Lieu",
                "owner": "voh288256@gmail.com",
                "root_folder_id": cfg["root_folder_id"],
                "total_items": len(catalog_items),
                "items": catalog_items,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"[3/3] Saved {len(catalog_items)} owned Drive items to {CATALOG_PATH}!")


def rescan_owned_warehouse() -> None:
    cfg = load_or_init_drive_config()
    kho_id = cfg["kho_nguyen_lieu_id"]

    # Preserve existing durations if already known
    old_dur: dict[str, float] = {}
    if CATALOG_PATH.exists():
        old = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
        for it in old.get("items", []):
            if it.get("duration_sec"):
                old_dur[it["name"]] = float(it["duration_sec"])

    items_out: list[dict] = []

    def walk(folder_id: str, top_cat: str, rel_grp: str) -> None:
        for entry in ls_folder(folder_id):
            nm = entry["name"]
            if nm == ".DS_Store":
                continue
            if entry.get("mimeType") == FOLDER_MIME:
                nxt_cat = top_cat or nm
                nxt_grp = f"{rel_grp}/{nm}".strip("/") if top_cat else ""
                walk(str(entry["id"]), nxt_cat, nxt_grp)
            else:
                items_out.append(
                    {
                        "id": str(entry["id"]),
                        "category": top_cat or "Khác",
                        "group": rel_grp or top_cat,
                        "name": nm,
                        "duration_sec": old_dur.get(nm, 0.0),
                        "size_mb": round(int(entry.get("size") or 0) / (1024 * 1024), 2),
                        "md5": str(entry.get("md5Checksum") or ""),
                        "path": f"{top_cat}/{rel_grp}/{nm}".replace("//", "/"),
                    }
                )

    walk(kho_id, "", "")
    CATALOG_PATH.write_text(
        json.dumps(
            {
                "warehouse_name": "skill-video-vohang/03_Kho_Nguyen_Lieu",
                "owner": "voh288256@gmail.com",
                "root_folder_id": cfg["root_folder_id"],
                "total_items": len(items_out),
                "items": items_out,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"Rescanned owned warehouse cleanly: {len(items_out)} items saved to {CATALOG_PATH}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Bootstrap or rescan skill-video-vohang Drive warehouse.")
    ap.add_argument("--bootstrap-from-brand-a", action="store_true")
    ap.add_argument("--rescan", action="store_true")
    ap.add_argument("--csv-hint", default="", help="Optional path to Danh_muc_toan_kho.csv for durations")
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()

    if args.bootstrap_from_brand_a:
        hint = Path(args.csv_hint) if args.csv_hint else None
        bootstrap_from_brand_a(hint, workers=args.workers)
    elif args.rescan:
        rescan_owned_warehouse()
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
