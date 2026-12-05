#!/usr/bin/env python3
"""Generate the Full-Frame 9:16 Composite Storyboard Review Document (~6s snapshot pass).

1. Compiles `storyboard.json` -> `hf_build/index.html` (`0.1s`).
2. Captures full `1080x1920` composite frames at the midpoint of every scene via
   `npx --yes hyperframes snapshot` (~6s, BEFORE heavy MP4 render).
3. Copies composite frames into `--artifact-dir` (if provided) and emits a clean
   Markdown Storyboard table showing exact speaker size (`hero` / `pip_left` / `bottom_card` / `hidden`),
   real screen action, bold `#FDE047` subtitle keywords, and cut retake log.
"""
import argparse
import json
import shutil
import subprocess
from pathlib import Path

from compile_reel_huong_b import compile_project


def render_storyboard_doc(storyboard_path: Path, artifact_dir: Path | None = None) -> Path:
    sb = json.loads(storyboard_path.read_text(encoding="utf-8"))
    comp_res = compile_project(storyboard_path)
    build_dir = Path(comp_res["build_dir"])
    project_dir = storyboard_path.parent

    scenes = sb.get("scenes", [])
    at_times = []
    for sc in scenes:
        mid = round(0.5 * (float(sc["start"]) + float(sc["end"])), 2)
        at_times.append(str(mid))

    snap_dir = project_dir / "_storyboard_frames"
    snap_dir.mkdir(parents=True, exist_ok=True)

    npx_bin = shutil.which("npx") or "npx"
    subprocess.run(
        [npx_bin, "--yes", "hyperframes", "snapshot", str(build_dir), "--at", ",".join(at_times), "--out", str(snap_dir)],
        check=True,
    )

    frame_files = sorted(snap_dir.glob("frame-*.png"))
    embed_dir = (artifact_dir / f"sb_{project_dir.name}") if artifact_dir else snap_dir
    embed_dir.mkdir(parents=True, exist_ok=True)

    embed_paths: list[str] = []
    telegram_jpegs: list[str] = []
    ffmpeg_bin = shutil.which("ffmpeg")
    for idx, fp in enumerate(frame_files[: len(scenes)]):
        dst = embed_dir / f"scene_{idx + 1:02d}.png"
        if fp.resolve() != dst.resolve():
            shutil.copy2(fp, dst)
        embed_paths.append(str(dst.resolve()).replace("\\", "/"))

        jpg_dst = embed_dir / f"scene_{idx + 1:02d}.jpg"
        if ffmpeg_bin:
            subprocess.run(
                [ffmpeg_bin, "-y", "-i", str(dst), "-q:v", "3", str(jpg_dst), "-loglevel", "error"],
                check=False,
            )
        if jpg_dst.exists():
            telegram_jpegs.append(str(jpg_dst.resolve()).replace("\\", "/"))
        else:
            telegram_jpegs.append(str(dst.resolve()).replace("\\", "/"))

    subtitles = sb.get("subtitles", [])
    meta = sb.get("meta", {})
    cuts = sb.get("cut_segments", [])

    md_lines = [
        "# BẢNG STORYBOARD KHUNG HÌNH GHÉP THỰC TẾ (`9:16`)",
        "",
        "> [!IMPORTANT]",
        f"> - **Dự án:** `{meta.get('title', '')}` (`{meta.get('total_duration', 0)}s`)",
        f"> - **Filter người nói:** `{meta.get('filter_preset', '01_Moc_Sang_Am_Nhanh')}`",
        "> - **Cách duyệt:** Xem nguyên khung `1080x1920` của từng cảnh bên dưới (gồm cỡ mặt thật + màn hình thao tác + phụ đề). Nhắn **\"duyệt\"** để xuất MP4, hoặc nhắn đổi `speaker_layout` (`hero` / `pip_left` / `bottom_card` / `hidden`) / sửa chữ bất kỳ cảnh nào.",
        "",
        "---",
        "",
        "## 1. Bảng Các Phân Cảnh Đã Ghép Nguyên Khung `1080x1920`",
        "",
        "| Phân cảnh & Cỡ mặt (`speaker_layout`) | Ảnh chụp nguyên khung `9:16` | Phụ đề *(in đậm = tô vàng `#FDE047`)* |",
        "| :--- | :---: | :--- |",
    ]

    for idx, sc in enumerate(scenes):
        s_st = float(sc["start"])
        s_en = float(sc["end"])
        lay = sc.get("speaker_layout", "pip_left")
        img_md = f"![Cảnh {idx + 1}]({embed_paths[idx]})" if idx < len(embed_paths) else "(Chưa có ảnh)"

        sc_subs = []
        for c in subtitles:
            mid_c = 0.5 * (float(c["start"]) + float(c["end"]))
            if s_st - 0.05 <= mid_c <= s_en + 0.05:
                kw = f'**{c["kw"]}**' if c.get("kw") else ""
                sc_subs.append(f'- {c.get("pre", "")}{kw}{c.get("post", "")}'.strip())
        subs_txt = "<br>".join(sc_subs) if sc_subs else "*(Không có lời thoại)*"

        col1 = f'**Cảnh {idx + 1} · {sc.get("step_badge", "")}**<br>`{s_st:.1f}s - {s_en:.1f}s`<br>Cỡ mặt: `{lay}`'
        md_lines.append(f"| {col1} | {img_md} | {subs_txt} |")

    md_lines.extend(["", "---", "", "## 2. Nhật Ký Các Đoạn Nháp / Vấp Đã Lọc Bỏ", ""])
    if not cuts:
        md_lines.append("- Không có đoạn nói lặp nào bị cắt bỏ.")
    else:
        for c in cuts:
            md_lines.append(
                f'- `{c.get("raw_start", 0):.2f}s -> {c.get("raw_end", 0):.2f}s` ({c.get("reason", "Nháp")}): *"{c.get("transcript", "")}"*'
            )

    md_text = "\n".join(md_lines).replace("\u2014", "-") + "\n"
    out_md = (artifact_dir / f"storyboard_{project_dir.name}.md") if artifact_dir else (project_dir / "STORYBOARD_DUYET.md")
    out_md.write_text(md_text, encoding="utf-8")
    return out_md, telegram_jpegs


def main() -> None:
    ap = argparse.ArgumentParser(description="Render 9:16 composite storyboard review document.")
    ap.add_argument("--storyboard", required=True)
    ap.add_argument("--artifact-dir", default="", help="Optional Antigravity artifact dir for inline preview")
    args = ap.parse_args()

    art = Path(args.artifact_dir).resolve() if args.artifact_dir else None
    out, jpegs = render_storyboard_doc(Path(args.storyboard).resolve(), art)
    print(json.dumps({"storyboard_doc": str(out), "frame_jpegs": jpegs}, ensure_ascii=False))


if __name__ == "__main__":
    main()
