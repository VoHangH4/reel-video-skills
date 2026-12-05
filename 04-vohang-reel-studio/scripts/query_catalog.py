#!/usr/bin/env python3
"""Token-saving local catalog search for 04-vohang-reel-studio.

Instead of reading 723+ rows into LLM context, run this CLI to return only the top N matches.
"""
import argparse
import json
import unicodedata
from pathlib import Path

STUDIO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CATALOG = STUDIO_ROOT / "resources" / "drive_catalog.json"


def fold_vi(text: str) -> str:
    s = str(text or "").lower().replace("đ", "d")
    nfkd = unicodedata.normalize("NFKD", s)
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch))


def search_entries(
    catalog: list[dict],
    category: str = "",
    group: str = "",
    query: str = "",
    limit: int = 5,
) -> list[dict]:
    cat_f = fold_vi(category)
    grp_f = fold_vi(group)
    q_tokens = [t for t in fold_vi(query).split() if t]

    scored: list[tuple[int, dict]] = []
    for item in catalog:
        i_cat = fold_vi(item.get("category", ""))
        i_grp = fold_vi(item.get("group", ""))
        i_name = fold_vi(item.get("name", ""))
        haystack = f"{i_cat} {i_grp} {i_name}"

        if cat_f and cat_f not in i_cat:
            continue
        if grp_f and grp_f not in i_grp:
            continue

        score = 1
        matched_all = True
        for tok in q_tokens:
            if tok in i_name:
                score += 5
            elif tok in i_grp:
                score += 3
            elif tok in haystack:
                score += 1
            else:
                matched_all = False
                break
        if not matched_all:
            continue
        scored.append((score, item))

    scored.sort(key=lambda x: (-x[0], str(x[1].get("name", ""))))
    return [it for _, it in scored[: max(1, int(limit))]]


def main() -> None:
    ap = argparse.ArgumentParser(description="Search local drive_catalog.json cleanly.")
    ap.add_argument("--catalog", default=str(DEFAULT_CATALOG))
    ap.add_argument("--category", default="", help="e.g. 'nhac', 'am thanh', 'lottie', 'b roll', 'filter'")
    ap.add_argument("--group", default="", help="Subfolder/industry filter, e.g. 'piano', 'ke toan', 'pop'")
    ap.add_argument("--query", default="", help="Keywords to match")
    ap.add_argument("--limit", type=int, default=5)
    args = ap.parse_args()

    cat_path = Path(args.catalog)
    if not cat_path.exists():
        print(json.dumps({"error": f"Catalog not found at {cat_path}. Run clone_and_sync_drive.py first."}, ensure_ascii=False))
        return

    data = json.loads(cat_path.read_text(encoding="utf-8"))
    items = data.get("items", data) if isinstance(data, dict) else data
    matches = search_entries(items, category=args.category, group=args.group, query=args.query, limit=args.limit)
    print(json.dumps({"count": len(matches), "matches": matches}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
