#!/usr/bin/env python3
"""Deterministic 9:16 HyperFrames Compiler for 04-vohang-reel-studio (Hướng B Đại Lâm Mộc).

Compiles <project>/storyboard.json -> <project>/hf_build/{index.html, hyperframes.json, phu-de.srt}
with 0 LLM HTML-generation tokens, 0 em-dashes, GPU-smooth `speaker_layout` morphing
(`hero`, `pip_left`, `bottom_card`, `hidden`), and 7 built-in `visual_type` templates.
"""
import argparse
import html as html_lib
import json
import shutil
from pathlib import Path

STUDIO_ROOT = Path(__file__).resolve().parent.parent
BRAND_KIT_PATH = STUDIO_ROOT / "resources" / "brand_kit.json"
STUDIO_RES = STUDIO_ROOT / "resources"
MINHDO_RES = Path.home() / ".gemini" / "config" / "skills" / "minhdo-tutorial-video-factory" / "resources"
EMBLEM_PRIMARY = STUDIO_RES / "brand" / "emblem.png"
EMBLEM_FALLBACK = STUDIO_ROOT.parent / "output" / "VIDEO-HUONG-DAN" / "02-go-viec-cho-nguoi-nhieu-vai" / "assets" / "brand" / "vohang-mexanhla-emblem.png"

CURSOR_SVG = (
    '<svg viewBox="0 0 36 36" width="44" height="44" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<path d="M5 3L30 16.5L18.2 19.6L13.5 31L5 3Z" fill="#FFFFFF" stroke="#0B0F17" '
    'stroke-width="2.6" stroke-linejoin="round"/></svg>'
)

# Transform-only choreography relative to base #vid-stage (left:48, top:1388, w:248, h:326, origin 0% 0%)
SPEAKER_TRANSFORMS = {
    "pip_left": {"x": 0, "y": 0, "scale": 1.0, "opacity": 1.0},
    "hero": {"x": 132, "y": -1048, "scale": 2.9, "opacity": 1.0},
    "bottom_card": {"x": 224, "y": -330, "scale": 2.15, "opacity": 1.0},
    "hidden": {"x": 0, "y": 0, "scale": 0.92, "opacity": 0.0},
}


def esc(val: str) -> str:
    # Enforce global rules: replace em-dash U+2014 and bullet U+2022 with clean middle dot / hyphen
    cleaned = str(val or "").replace("\u2014", "-").replace("\u2022", "\u00b7")
    return html_lib.escape(cleaned)


def copy_if_needed(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.exists() and not dst.exists():
        shutil.copy2(src, dst)


def fmt_srt_time(seconds: float) -> str:
    ms_total = max(0, int(round(seconds * 1000)))
    hh = ms_total // 3600000
    rem = ms_total % 3600000
    mm = rem // 60000
    rem %= 60000
    ss = rem // 1000
    ms = rem % 1000
    return f"{hh:02d}:{mm:02d}:{ss:02d},{ms:03d}"


def build_srt(subtitles: list[dict]) -> str:
    blocks = []
    for idx, c in enumerate(subtitles, start=1):
        txt = f'{c.get("pre", "")}{c.get("kw", "")}{c.get("post", "")}'.strip()
        txt = txt.replace("\u2014", "-")
        blocks.append(f"{idx}\n{fmt_srt_time(float(c['start']))} --> {fmt_srt_time(float(c['end']))}\n{txt}\n")
    return "\n".join(blocks)


def render_scene_html(idx: int, sc: dict, build_dir: Path, project_dir: Path) -> tuple[str, list[str]]:
    sid = sc["id"]
    s_start = float(sc["start"])
    s_dur = round(float(sc["end"]) - s_start, 3)
    vtype = sc.get("visual_type", "screen_spotlight")
    vp = sc.get("visual_payload", {}) or {}
    h_sans = esc(sc.get("header_sans", ""))
    h_hand = esc(sc.get("header_hand", ""))
    badge = esc(sc.get("step_badge", f"PHẦN {idx}"))
    p = f"sc{idx}"
    js_lines: list[str] = []

    header_block = f"""
          <div class="sec-header">
            <div class="h-sans">{h_sans}</div>
            <div class="h-hand-wrap">
              <span class="h-hand">{h_hand}</span>
              <svg class="h-rule" viewBox="0 0 420 15">
                <path d="M 10 10 Q 210 3, 410 9" stroke="#16A34A" stroke-width="5" stroke-linecap="round" fill="none"/>
              </svg>
            </div>
          </div>"""

    body_block = ""

    if vtype == "hero_talking":
        note = esc(vp.get("note", ""))
        note_html = f'<div class="hero-note-pill">{note}</div>' if note else ""
        body_block = note_html

    elif vtype == "floating_cards":
        cards = vp.get("cards", [])[:3]
        c_els = []
        for ci, card in enumerate(cards, start=1):
            cid = f"{p}-fc-{ci}"
            c_els.append(
                f'            <div id="{cid}" class="fl-card">\n'
                f'              <div class="fl-num">{ci}</div>\n'
                f'              <div class="fl-txt">\n'
                f'                <div class="fl-title">{esc(card.get("title", ""))}</div>\n'
                f'                <div class="fl-desc">{esc(card.get("desc", ""))}</div>\n'
                f'              </div>\n'
                f'            </div>'
            )
            at_t = round(s_start + 0.15 + (ci - 1) * 0.35, 3)
            js_lines.append(
                f'      tl.fromTo("#{cid}", {{ opacity: 0, y: 22 }}, {{ opacity: 1, y: 0, duration: 0.38, ease: "power3.out" }}, {at_t});'
            )
        body_block = f'          <div class="fl-stack">\n' + "\n".join(c_els) + "\n          </div>"

    elif vtype == "broll_showcase":
        broll_rel = vp.get("video", "") or vp.get("image", "")
        caption = esc(vp.get("caption", ""))
        media_tag = '<div class="empty-screen-placeholder">B-roll từ Kho Drive skill-video-vohang</div>'
        if broll_rel:
            src_cand = project_dir / broll_rel
            if src_cand.exists():
                dst_f = build_dir / "assets" / "screens" / src_cand.name
                copy_if_needed(src_cand, dst_f)
                if src_cand.suffix.lower() in (".mp4", ".mov", ".webm"):
                    media_tag = (
                        f'<video class="clip broll-vid" src="assets/screens/{src_cand.name}" '
                        f'data-start="{s_start}" data-duration="{s_dur}" data-track-index="9" muted playsinline></video>'
                    )
                else:
                    media_tag = f'<img class="screen-fit-img" src="assets/screens/{src_cand.name}" alt="B-roll" />'
        cap_tag = f'<div class="broll-cap">{caption}</div>' if caption else ""
        body_block = f'          <div class="browser-stage"><div class="sc-viewport" style="height:1022px;">{media_tag}{cap_tag}</div></div>'

    elif vtype == "split_comparison":
        left_img = vp.get("left_image", "")
        right_img = vp.get("right_image", "")
        for rel in (left_img, right_img):
            if rel and (project_dir / rel).exists():
                copy_if_needed(project_dir / rel, build_dir / "assets" / "screens" / Path(rel).name)
        l_tag = f'<img src="assets/screens/{Path(left_img).name}" alt="Before" />' if left_img else '<div class="empty-screen-placeholder">Trước</div>'
        r_tag = f'<img src="assets/screens/{Path(right_img).name}" alt="After" />' if right_img else '<div class="empty-screen-placeholder">Sau</div>'
        body_block = f"""
          <div class="browser-stage">
            <div class="chrome-bar">
              <div class="chrome-dots"><span style="background:#EF4444;"></span><span style="background:#F59E0B;"></span><span style="background:#10B981;"></span></div>
              <div class="chrome-url-box"><div class="chrome-url-left"><span class="chrome-lock">SO SÁNH</span><span class="chrome-url-txt">{esc(vp.get("url", "Đối chiếu trực quan"))}</span></div><span class="chrome-status-pill">{badge}</span></div>
            </div>
            <div class="sc-viewport">
              <div class="split-stage">
                <div class="sp-card"><div class="sp-img-wrap">{l_tag}</div><div class="sp-foot"><span class="sp-badge-bad">{esc(vp.get("left_tag", "Cách cũ"))}</span><div class="sp-title">{esc(vp.get("left_title", ""))}</div><div class="sp-desc">{esc(vp.get("left_desc", ""))}</div></div></div>
                <div id="{p}-good" class="sp-card is-good"><div class="sp-img-wrap">{r_tag}</div><div class="sp-foot"><span class="sp-badge-good">{esc(vp.get("right_tag", "Cách mới"))}</span><div class="sp-title">{esc(vp.get("right_title", ""))}</div><div class="sp-desc">{esc(vp.get("right_desc", ""))}</div></div></div>
              </div>
            </div>
          </div>"""
        js_lines.append(
            f'      tl.fromTo("#{p}-good", {{ opacity: 0.5, scale: 0.97 }}, {{ opacity: 1, scale: 1, duration: 0.45, ease: "back.out(1.4)" }}, {round(s_start + min(1.5, s_dur * 0.35), 3)});'
        )

    elif vtype == "outro_recap":
        steps = vp.get("steps", [])[:3]
        cards_h = []
        for si, st in enumerate(steps, start=1):
            rc_id = f"{p}-rc-{si}"
            cards_h.append(
                f'                  <div id="{rc_id}" class="rc-card">\n'
                f'                    <div class="rc-num">{si}</div>\n'
                f'                    <div class="rc-title">{esc(st.get("title", ""))}</div>\n'
                f'                    <div class="rc-desc">{esc(st.get("desc", ""))}</div>\n'
                f'                  </div>'
            )
            js_lines.append(
                f'      tl.fromTo("#{rc_id}", {{ opacity: 0, y: 16 }}, {{ opacity: 1, y: 0, duration: 0.32, ease: "power2.out" }}, {round(s_start + 0.15 + (si - 1) * 0.18, 3)});'
            )
        feat_rel = vp.get("featured_image", "")
        if feat_rel and (project_dir / feat_rel).exists():
            copy_if_needed(project_dir / feat_rel, build_dir / "assets" / "screens" / Path(feat_rel).name)
            feat_h = f'<img src="assets/screens/{Path(feat_rel).name}" alt="Kết quả" />'
        else:
            feat_h = '<div class="empty-screen-placeholder">Tổng kết thực hành</div>'
        quote = esc(vp.get("quote", "Áp dụng từng bước gọn gàng và kiểm lại kết quả thực tế."))
        body_block = f"""
          <div class="browser-stage">
            <div class="chrome-bar">
              <div class="chrome-dots"><span style="background:#EF4444;"></span><span style="background:#F59E0B;"></span><span style="background:#10B981;"></span></div>
              <div class="chrome-url-box"><div class="chrome-url-left"><span class="chrome-lock">TỔNG KẾT</span><span class="chrome-url-txt">Võ Hằng · Mẹ Xanh Lá</span></div><span class="chrome-status-pill">Lưu nhanh</span></div>
            </div>
            <div class="sc-viewport">
              <div class="recap-stage">
                <div class="recap-hero">
                  <div class="recap-photo">{feat_h}</div>
                  <div class="recap-prompt-card"><div class="rp-kicker">GHI NHỚ CỐT LÕI</div><div class="rp-quote">{quote}</div></div>
                </div>
                <div class="recap-grid">
{chr(10).join(cards_h)}
                </div>
                <div class="recap-cta"><span>VÕ HẰNG · MẸ XANH LÁ</span><span class="hl">Gỡ việc cho người nhiều vai · #vohangmexanhla</span></div>
              </div>
            </div>
          </div>"""

    else:
        # Default: `screen_spotlight` / `live_prompt_typing` (real captured browser screen or video + zoom + hl-box + callout + cursor!)
        url_txt = esc(vp.get("url", "https://chatgpt.com"))
        img_rel = vp.get("image", "")
        after_rel = vp.get("after_image", "")
        vid_rel = vp.get("screen_video", "")

        main_vis = '<div class="empty-screen-placeholder">Màn hình thao tác trực tiếp (Live Browser Capture)</div>'
        if vid_rel and (project_dir / vid_rel).exists():
            copy_if_needed(project_dir / vid_rel, build_dir / "assets" / "screens" / Path(vid_rel).name)
            main_vis = (
                f'<video class="clip screen-fit-img" src="assets/screens/{Path(vid_rel).name}" '
                f'data-start="{s_start}" data-duration="{s_dur}" data-track-index="9" muted playsinline></video>'
            )
        elif img_rel and (project_dir / img_rel).exists():
            copy_if_needed(project_dir / img_rel, build_dir / "assets" / "screens" / Path(img_rel).name)
            main_vis = f'<img class="screen-fit-img" src="assets/screens/{Path(img_rel).name}" alt="Giao diện thực tế" />'

        after_tag = ""
        if after_rel and (project_dir / after_rel).exists():
            copy_if_needed(project_dir / after_rel, build_dir / "assets" / "screens" / Path(after_rel).name)
            after_tag = f'<img id="{p}-after" class="screen-fit-img" src="assets/screens/{Path(after_rel).name}" alt="Sau thao tác" style="opacity:0;" />'

        hl_tag = ""
        hl = vp.get("highlight_box")
        if hl:
            w_cls = " is-warn" if hl.get("style") == "warn" else ""
            hl_tag = (
                f'<div id="{p}-hl" class="hl-box{w_cls}" '
                f'style="left:{hl.get("left", 180)}px; top:{hl.get("top", 220)}px; width:{hl.get("width", 360)}px; height:{hl.get("height", 80)}px;"></div>'
            )
            at_hl = round(s_start + float(hl.get("at_sec", 0.45)), 3)
            js_lines.append(f'      tl.set("#{p}-hl", {{ opacity: 0 }}, 0);')
            js_lines.append(f'      tl.to("#{p}-hl", {{ opacity: 1, duration: 0.25 }}, {at_hl});')

        cur_tags = ""
        cur = vp.get("cursor")
        if cur:
            tx = int(cur.get("to_x", 420))
            ty = int(cur.get("to_y", 420))
            fx = int(cur.get("from_x", tx + 140))
            fy = int(cur.get("from_y", max(120, ty - 120)))
            at_c = round(s_start + float(cur.get("at_sec", 0.35)), 3)
            clk_t = round(at_c + 0.55, 3)
            cur_tags = (
                f'<div id="{p}-rip" class="ui-ripple" style="left:{tx}px; top:{ty}px;"></div>'
                f'<div id="{p}-cur" class="ui-cursor">{CURSOR_SVG}</div>'
            )
            js_lines.append(f'      tl.set("#{p}-rip", {{ opacity: 0, scale: 0.3 }}, 0);')
            js_lines.append(f'      tl.fromTo("#{p}-cur", {{ x: {fx}, y: {fy}, scale: 1 }}, {{ x: {tx}, y: {ty}, duration: 0.52, ease: "power3.inOut" }}, {at_c});')
            if cur.get("click", True):
                js_lines.append(f'      tl.to("#{p}-cur", {{ scale: 0.82, duration: 0.08 }}, {clk_t});')
                js_lines.append(f'      tl.to("#{p}-cur", {{ scale: 1.0, duration: 0.12, ease: "back.out(2)" }}, {round(clk_t + 0.09, 3)});')
                js_lines.append(f'      tl.fromTo("#{p}-rip", {{ opacity: 0.95, scale: 0.3 }}, {{ opacity: 0, scale: 1.7, duration: 0.45, ease: "power2.out", immediateRender: false }}, {clk_t});')
                if after_tag:
                    js_lines.append(f'      tl.set("#{p}-after", {{ opacity: 0 }}, 0);')
                    js_lines.append(f'      tl.to("#{p}-after", {{ opacity: 1, duration: 0.32 }}, {round(clk_t + 0.22, 3)});')

        zm = vp.get("zoom")
        if zm:
            z_sc = float(zm.get("scale", 1.22))
            z_or = zm.get("origin", "50% 50%")
            z_at = round(s_start + float(zm.get("at_sec", 0.4)), 3)
            js_lines.append(f'      tl.to("#{p}-cam", {{ scale: {z_sc}, transformOrigin: "{z_or}", duration: 0.85, ease: "power3.inOut" }}, {z_at});')

        co_tag = ""
        co = vp.get("callout")
        if co:
            w_cls = " is-warn" if co.get("style") == "warn" else ""
            pos_css = "right:24px; bottom:28px;" if co.get("pos") != "bottom-left" else "left:24px; bottom:28px;"
            co_tag = (
                f'<div id="{p}-co" class="callout-card{w_cls}" style="{pos_css}">'
                f'<span class="callout-tag">{esc(co.get("tag", "ĐIỂM NHẤN"))}</span>'
                f'<div class="callout-h">{esc(co.get("heading", ""))}</div>'
                f'<div class="callout-p">{esc(co.get("body", ""))}</div></div>'
            )
            at_co = round(s_start + float(co.get("at_sec", 0.55)), 3)
            js_lines.append(f'      tl.set("#{p}-co", {{ opacity: 0, y: 12 }}, 0);')
            js_lines.append(f'      tl.to("#{p}-co", {{ opacity: 1, y: 0, duration: 0.3, ease: "power2.out" }}, {at_co});')

        body_block = f"""
          <div class="browser-stage">
            <div class="chrome-bar">
              <div class="chrome-dots"><span style="background:#EF4444;"></span><span style="background:#F59E0B;"></span><span style="background:#10B981;"></span></div>
              <div class="chrome-url-box"><div class="chrome-url-left"><span class="chrome-lock">HTTPS</span><span class="chrome-url-txt">{url_txt}</span></div><span class="chrome-status-pill">{badge}</span></div>
            </div>
            <div class="sc-viewport" data-layout-allow-overflow>
              <div id="{p}-cam" class="camera-rig" data-layout-allow-overflow>
                {main_vis}
                {after_tag}
                {hl_tag}
                {cur_tags}
              </div>
              {co_tag}
            </div>
          </div>"""

    sec_html = (
        f'      <section id="{sid}" class="clip" data-start="{s_start}" data-duration="{s_dur}" data-track-index="1">\n'
        f'        <div id="{p}-in">{header_block}\n{body_block}\n        </div>\n'
        f'      </section>'
    )
    return sec_html, js_lines


def compile_project(storyboard_path: Path) -> dict:
    sb = json.loads(storyboard_path.read_text(encoding="utf-8"))
    bk = json.loads(BRAND_KIT_PATH.read_text(encoding="utf-8"))
    colors = bk["colors"]

    project_dir = storyboard_path.parent
    build_dir = project_dir / "hf_build"
    for sub in ("fonts", "js", "sfx", "video", "audio", "screens", "brand"):
        (build_dir / "assets" / sub).mkdir(parents=True, exist_ok=True)

    # Bundle offline fonts, GSAP, SFX, emblem (self-contained in STUDIO_RES first, MINHDO_RES fallback)
    for font_dir in (STUDIO_RES / "fonts", MINHDO_RES / "fonts"):
        if font_dir.exists():
            for f in font_dir.iterdir():
                if f.is_file():
                    copy_if_needed(f, build_dir / "assets" / "fonts" / f.name)
    for gsap_cand in (STUDIO_RES / "js" / "gsap.min.js", MINHDO_RES / "js" / "gsap.min.js"):
        if gsap_cand.exists():
            copy_if_needed(gsap_cand, build_dir / "assets" / "js" / "gsap.min.js")
            break

    sfx_cat = {}
    sfx_cat_path = MINHDO_RES / "sfx" / "sfx_catalog.json"
    if sfx_cat_path.exists():
        sfx_cat = json.loads(sfx_cat_path.read_text(encoding="utf-8"))
        for item in sfx_cat.values():
            copy_if_needed(MINHDO_RES / "sfx" / item["file"], build_dir / "assets" / "sfx" / item["file"])

    for emb_cand in (EMBLEM_PRIMARY, EMBLEM_FALLBACK):
        if emb_cand.exists():
            copy_if_needed(emb_cand, build_dir / "assets" / "brand" / "emblem.png")
            break

    # Copy processed speaker video & voice
    aroll_src = project_dir / "media" / "aroll_processed.mp4"
    voice_src = project_dir / "media" / "voice_clean.wav"
    bgm_src = project_dir / "media" / "bgm.wav"
    if aroll_src.exists():
        shutil.copy2(aroll_src, build_dir / "assets" / "video" / "aroll.mp4")
    if voice_src.exists():
        shutil.copy2(voice_src, build_dir / "assets" / "audio" / "voice_clean.wav")
    has_bgm = bgm_src.exists()
    if has_bgm:
        shutil.copy2(bgm_src, build_dir / "assets" / "audio" / "bgm.wav")

    scenes = sb.get("scenes", [])
    dur = float(sb["meta"].get("total_duration") or (scenes[-1]["end"] if scenes else 10.0))
    step_nums = [int(s.get("step_index", 0)) for s in scenes if int(s.get("step_index", 0)) > 0]
    total_steps = max(step_nums) if step_nums else 3

    scene_blocks = []
    hud_clips = []
    all_js_lines = []
    pending_sfx: list[tuple[float, str, float]] = []

    # Speaker layout timeline choreography (pure transform x/y/scale/opacity!)
    for idx, sc in enumerate(scenes, start=1):
        sec_h, sc_js = render_scene_html(idx, sc, build_dir, project_dir)
        scene_blocks.append(sec_h)
        all_js_lines.extend(sc_js)

        lay_key = sc.get("speaker_layout", "pip_left")
        tf = SPEAKER_TRANSFORMS.get(lay_key, SPEAKER_TRANSFORMS["pip_left"])
        st_time = float(sc["start"])
        if idx == 1:
            all_js_lines.append(
                f'      tl.set("#vid-stage", {{ x: {tf["x"]}, y: {tf["y"]}, scale: {tf["scale"]}, opacity: {tf["opacity"]}, transformOrigin: "0% 0%" }}, 0);'
            )
        else:
            all_js_lines.append(
                f'      tl.to("#vid-stage", {{ x: {tf["x"]}, y: {tf["y"]}, scale: {tf["scale"]}, opacity: {tf["opacity"]}, duration: 0.52, ease: "power3.inOut" }}, {max(0.0, round(st_time - 0.12, 3))});'
            )

        # HUD clip
        s_idx = int(sc.get("step_index", 0))
        dots = []
        for n in range(1, total_steps + 1):
            cls = "step-dot"
            if sc.get("visual_type") == "outro_recap" or s_idx > n:
                cls += " is-done"
            elif s_idx == n:
                cls += " is-active"
            dots.append(f'<span class="{cls}">{n}</span>')
        s_dur = round(float(sc["end"]) - st_time, 3)
        hud_clips.append(
            f'      <div id="hud-{idx}" class="clip hud-clip" data-start="{st_time}" data-duration="{s_dur}" data-track-index="2">\n'
            f'        <div class="hud-bar">\n'
            f'          <div class="brand-chip"><img src="assets/brand/emblem.png" alt="Logo" /><span>VÕ HẰNG · MẸ XANH LÁ</span></div>\n'
            f'          <div class="hud-steps"><span class="hud-step-lbl">{esc(sc.get("step_badge", ""))}</span>{"".join(dots)}</div>\n'
            f'        </div>\n'
            f'      </div>'
        )

        for ev in sc.get("sfx", []) or []:
            sname = str(ev.get("sound", "")).strip()
            if sname in sfx_cat:
                pending_sfx.append((round(st_time + float(ev.get("at_sec", 0.15)), 3), sname, float(ev.get("volume", 0.22))))

    # Subtitle clips (positioning adapts automatically whether speaker is pip_left or centered!)
    subtitles = sb.get("subtitles", [])
    cue_clips = []
    cue_js = []
    for ci, c in enumerate(subtitles, start=1):
        cs = float(c["start"])
        ce = min(dur - 0.04, float(c["end"]))
        cdur = round(max(0.15, ce - cs), 3)
        cid = c.get("id") or f"c{ci:02d}"
        # Check active scene speaker_layout at cue midpoint
        mid_t = 0.5 * (cs + ce)
        active_lay = "pip_left"
        for sc in scenes:
            if float(sc["start"]) <= mid_t <= float(sc["end"]):
                active_lay = sc.get("speaker_layout", "pip_left")
                break
        sub_cls = "sub-host is-pip" if active_lay == "pip_left" else "sub-host is-center"
        pre_h = f'<span>{esc(c.get("pre", ""))}</span>' if c.get("pre") else ""
        kw_h = f'<span class="sub-kw">{esc(c.get("kw", ""))}</span>' if c.get("kw") else ""
        post_h = f'<span>{esc(c.get("post", ""))}</span>' if c.get("post") else ""
        cue_clips.append(
            f'      <div id="sub-host-{ci}" class="clip {sub_cls}" data-start="{cs}" data-duration="{cdur}" data-track-index="3" data-layout-allow-caption-zone>\n'
            f'        <div id="{cid}" class="sub-pill">{pre_h}{kw_h}{post_h}</div>\n'
            f'      </div>'
        )
        cue_js.append({"id": cid, "start": cs, "dur": cdur})

    # SFX lane allocation across tracks 6, 7, 8
    lane_ends = {6: 0.0, 7: 0.0, 8: 0.0}
    sfx_tags = []
    for si, (at_s, sname, vol) in enumerate(sorted(pending_sfx, key=lambda x: x[0]), start=1):
        sdur = float(sfx_cat[sname]["duration"])
        if at_s + sdur >= dur - 0.08:
            continue
        lane = 6
        for cand_l in (6, 7, 8):
            if at_s >= lane_ends[cand_l] + 0.04:
                lane = cand_l
                break
        lane_ends[lane] = at_s + sdur
        sfx_tags.append(
            f'      <audio id="sfx-{si}" src="assets/sfx/{sfx_cat[sname]["file"]}" data-start="{at_s}" data-duration="{sdur}" data-track-index="{lane}" data-volume="{vol}"></audio>'
        )

    bgm_tag = (
        f'      <audio id="aud-bgm" src="assets/audio/bgm.wav" data-start="0" data-duration="{dur}" data-track-index="5" data-volume="0.18"></audio>'
        if has_bgm
        else ""
    )

    doc_html = f"""<!doctype html>
<html lang="vi">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>{esc(sb["meta"].get("title", "Võ Hằng · Mẹ Xanh Lá"))}</title>
    <script src="assets/js/gsap.min.js"></script>
    <style>
      @font-face {{ font-family: "BeVietnamPro"; src: url("assets/fonts/BeVietnamPro-Regular.ttf") format("truetype"); font-weight: 400; font-display: block; }}
      @font-face {{ font-family: "BeVietnamPro"; src: url("assets/fonts/BeVietnamPro-Medium.ttf") format("truetype"); font-weight: 500; font-display: block; }}
      @font-face {{ font-family: "BeVietnamPro"; src: url("assets/fonts/BeVietnamPro-SemiBold.ttf") format("truetype"); font-weight: 600; font-display: block; }}
      @font-face {{ font-family: "BeVietnamPro"; src: url("assets/fonts/BeVietnamPro-Bold.ttf") format("truetype"); font-weight: 700; font-display: block; }}
      @font-face {{ font-family: "BeVietnamPro"; src: url("assets/fonts/BeVietnamPro-ExtraBold.ttf") format("truetype"); font-weight: 800; font-display: block; }}
      @font-face {{ font-family: "JetBrainsMono"; src: url("assets/fonts/JetBrainsMono.ttf") format("truetype"); font-weight: 500; font-display: block; }}
      @font-face {{ font-family: "Mali"; src: url("assets/fonts/Mali-SemiBold.ttf") format("truetype"); font-weight: 600; font-display: block; }}
      @font-face {{ font-family: "Mali"; src: url("assets/fonts/Mali-Bold.ttf") format("truetype"); font-weight: 700; font-display: block; }}
      @font-face {{ font-family: "PatrickHand"; src: url("assets/fonts/PatrickHand-Regular.ttf") format("truetype"); font-weight: 400; font-display: block; }}

      :root {{
        --linen: {colors["linen"]};
        --card: {colors["card"]};
        --oat: {colors["oat"]};
        --ink: {colors["ink"]};
        --forest: {colors["forest"]};
        --muted: {colors["muted"]};
        --sprout: {colors["sprout"]};
        --sprout-dark: {colors["sprout_dark"]};
        --sun: {colors["sun"]};
        --sun-border: {colors["sun_border"]};
      }}

      * {{ box-sizing: border-box; margin: 0; padding: 0; }}
      html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: var(--linen); color: var(--ink); font-family: "BeVietnamPro", sans-serif; }}
      #root {{ position: relative; width: 1080px; height: 1920px; background: var(--linen); overflow: hidden; }}

      .bg-canvas {{ position: absolute; inset: 0; pointer-events: none; }}
      .bg-grid {{
        position: absolute; inset: 0;
        background-image: linear-gradient(to right, rgba(27,67,50,0.055) 1px, transparent 1px), linear-gradient(to bottom, rgba(27,67,50,0.055) 1px, transparent 1px);
        background-size: 48px 48px;
      }}
      .bg-leaf {{ position: absolute; top: 0; right: 0; width: 600px; height: 600px; }}
      .progress-track {{ position: absolute; top: 0; left: 0; width: 1080px; height: 7px; background: rgba(27,67,50,0.10); z-index: 60; }}
      .progress-fill {{ width: 100%; height: 100%; background: var(--sprout); transform-origin: 0% 50%; }}
      .clip {{ position: absolute; inset: 0; width: 1080px; height: 1920px; pointer-events: none; }}

      .hud-clip {{ z-index: 40; }}
      .hud-bar {{ position: absolute; top: 50px; left: 48px; right: 48px; display: flex; align-items: center; justify-content: space-between; }}
      .brand-chip {{ display: inline-flex; align-items: center; gap: 10px; padding: 8px 18px; border-radius: 999px; background: var(--card); border: 2px solid rgba(27,67,50,0.24); box-shadow: 0 6px 16px rgba(27,67,50,0.07); }}
      .brand-chip img {{ width: 26px; height: 26px; border-radius: 6px; display: block; }}
      .brand-chip span {{ font-size: 18px; font-weight: 800; color: var(--forest); letter-spacing: 0.03em; }}
      .hud-steps {{ display: inline-flex; align-items: center; gap: 8px; padding: 7px 14px; border-radius: 999px; background: var(--card); border: 2px solid rgba(27,67,50,0.20); }}
      .hud-step-lbl {{ font-size: 16px; font-weight: 800; color: var(--forest); padding-right: 4px; }}
      .step-dot {{ width: 28px; height: 28px; border-radius: 50%; display: inline-flex; align-items: center; justify-content: center; font-size: 15px; font-weight: 800; background: #E2E8F0; color: #64748B; }}
      .step-dot.is-active {{ background: var(--sun); color: #143324; border: 2px solid var(--sun-border); }}
      .step-dot.is-done {{ background: var(--sprout); color: #FFFFFF; }}

      .sec-header {{ position: absolute; top: 130px; left: 48px; right: 48px; text-align: center; }}
      .h-sans {{ font-size: 45px; font-weight: 800; color: var(--ink); line-height: 1.15; margin-bottom: 8px; }}
      .h-hand-wrap {{ display: inline-flex; flex-direction: column; align-items: center; }}
      .h-hand {{ font-family: "Mali", sans-serif; font-size: 39px; font-weight: 700; color: var(--ink); background: var(--sun); padding: 4px 22px; border-radius: 14px; line-height: 1.22; }}
      .h-rule {{ width: 420px; height: 15px; margin-top: 3px; }}

      .browser-stage {{ position: absolute; top: 298px; left: 44px; width: 992px; height: 1054px; background: var(--card); border-radius: 30px; border: 2.5px solid rgba(27,67,50,0.26); box-shadow: 0 24px 54px rgba(27,67,50,0.13); padding: 14px 16px 16px 16px; display: flex; flex-direction: column; gap: 12px; }}
      .chrome-bar {{ height: 50px; padding: 0 12px; display: flex; align-items: center; gap: 14px; background: #F4EFE4; border-radius: 16px; border: 1.5px solid rgba(27,67,50,0.14); }}
      .chrome-dots {{ display: flex; gap: 7px; }}
      .chrome-dots span {{ width: 12px; height: 12px; border-radius: 50%; }}
      .chrome-url-box {{ flex: 1; height: 34px; padding: 0 14px; border-radius: 10px; background: #FFFFFF; border: 1.5px solid #CBD5E1; display: flex; align-items: center; justify-content: space-between; }}
      .chrome-url-left {{ display: flex; align-items: center; gap: 8px; }}
      .chrome-lock {{ font-size: 12px; font-weight: 800; padding: 2px 7px; border-radius: 5px; background: #DCFCE7; color: #15803D; }}
      .chrome-url-txt {{ font-family: "JetBrainsMono", monospace; font-size: 16px; font-weight: 500; color: #1E293B; }}
      .chrome-status-pill {{ font-size: 15px; font-weight: 800; padding: 4px 13px; border-radius: 999px; background: var(--sun); color: #143324; border: 1.5px solid var(--sun-border); }}

      .sc-viewport {{ position: relative; width: 956px; height: 958px; border-radius: 20px; overflow: hidden; border: 2px solid #E2E8F0; background: #FFFFFF; }}
      .camera-rig {{ position: relative; width: 956px; height: 958px; background: #FFFFFF; }}
      .screen-fit-img {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: contain; background: #FFFFFF; display: block; }}
      .broll-vid {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; display: block; }}
      .empty-screen-placeholder {{ width: 100%; height: 100%; display: flex; align-items: center; justify-content: center; font-family: "Mali", sans-serif; font-size: 28px; color: var(--muted); background: var(--oat); }}
      .broll-cap {{ position: absolute; bottom: 20px; left: 24px; padding: 8px 18px; border-radius: 999px; background: rgba(19,34,28,0.88); color: var(--sun); font-family: "Mali", sans-serif; font-size: 24px; font-weight: 700; }}

      /* Floating Cards for Storytelling Mode */
      .fl-stack {{ position: absolute; top: 304px; left: 56px; right: 56px; display: flex; flex-direction: column; gap: 18px; }}
      .fl-card {{ background: var(--card); border: 2.5px solid rgba(27,67,50,0.22); border-radius: 26px; padding: 22px 26px; display: flex; align-items: center; gap: 20px; box-shadow: 0 16px 36px rgba(27,67,50,0.09); }}
      .fl-num {{ width: 52px; height: 52px; border-radius: 16px; background: var(--sun); border: 2px solid var(--sun-border); color: var(--ink); font-size: 26px; font-weight: 800; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }}
      .fl-title {{ font-size: 27px; font-weight: 800; color: var(--ink); margin-bottom: 4px; }}
      .fl-desc {{ font-size: 22px; font-weight: 500; color: var(--muted); line-height: 1.35; }}
      .hero-note-pill {{ position: absolute; top: 1300px; left: 50%; transform: translateX(-50%); padding: 10px 24px; border-radius: 999px; background: var(--sun); border: 2px solid var(--sun-border); font-family: "Mali", sans-serif; font-size: 26px; font-weight: 700; color: var(--ink); }}

      .hl-box {{ position: absolute; border-radius: 16px; border: 4px solid var(--sprout); box-shadow: 0 0 0 4px rgba(253,224,71,0.65); pointer-events: none; z-index: 25; }}
      .hl-box.is-warn {{ border-color: #DC2626; box-shadow: 0 0 0 4px rgba(254,202,202,0.8); }}
      .callout-card {{ position: absolute; z-index: 32; max-width: 430px; padding: 14px 20px; border-radius: 18px; background: #12261E; color: #FFFFFF; border: 2.5px solid var(--sun); box-shadow: 0 16px 36px rgba(15,23,42,0.28); }}
      .callout-card.is-warn {{ border-color: #FCA5A5; background: #450A0A; }}
      .callout-tag {{ display: inline-block; font-size: 13px; font-weight: 800; padding: 3px 10px; border-radius: 999px; background: var(--sun); color: var(--ink); margin-bottom: 5px; }}
      .callout-h {{ font-size: 20px; font-weight: 800; margin-bottom: 3px; }}
      .callout-p {{ font-size: 15px; color: #E2E8F0; line-height: 1.34; }}
      .ui-cursor {{ position: absolute; left: 0; top: 0; width: 44px; height: 44px; z-index: 36; pointer-events: none; filter: drop-shadow(0 6px 12px rgba(15,23,42,0.35)); }}
      .ui-ripple {{ position: absolute; width: 68px; height: 68px; margin-left: -34px; margin-top: -34px; border-radius: 50%; border: 4px solid var(--sprout); background: rgba(253,224,71,0.38); z-index: 34; opacity: 0; }}

      .split-stage {{ position: absolute; inset: 0; padding: 20px; display: grid; grid-template-columns: 1fr 1fr; gap: 18px; background: #F8FAFC; }}
      .sp-card {{ border-radius: 20px; overflow: hidden; background: #FFFFFF; border: 2.5px solid #CBD5E1; display: flex; flex-direction: column; }}
      .sp-card.is-good {{ border: 3.5px solid var(--sprout); box-shadow: 0 14px 32px rgba(22,163,74,0.18); }}
      .sp-img-wrap {{ width: 100%; height: 716px; overflow: hidden; }}
      .sp-img-wrap img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
      .sp-foot {{ flex: 1; padding: 14px 18px; display: flex; flex-direction: column; justify-content: center; gap: 5px; }}
      .sp-badge-bad {{ align-self: flex-start; font-size: 16px; font-weight: 800; padding: 4px 12px; border-radius: 999px; background: #FEE2E2; color: #991B1B; }}
      .sp-badge-good {{ align-self: flex-start; font-size: 16px; font-weight: 800; padding: 4px 12px; border-radius: 999px; background: var(--sun); color: #143324; }}
      .sp-title {{ font-size: 23px; font-weight: 800; color: var(--ink); }}
      .sp-desc {{ font-size: 17px; font-weight: 600; color: #475569; }}

      .recap-stage {{ position: absolute; inset: 0; padding: 28px; background: var(--card); display: flex; flex-direction: column; justify-content: space-between; gap: 20px; }}
      .recap-hero {{ display: grid; grid-template-columns: 1.15fr 1fr; gap: 20px; height: 495px; }}
      .recap-photo {{ border-radius: 20px; overflow: hidden; border: 3px solid var(--sprout); }}
      .recap-photo img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
      .recap-prompt-card {{ background: #F0FDF4; border: 2px solid rgba(22,163,74,0.35); border-radius: 20px; padding: 24px; display: flex; flex-direction: column; justify-content: center; gap: 12px; }}
      .rp-kicker {{ font-size: 16px; font-weight: 800; color: var(--sprout-dark); }}
      .rp-quote {{ font-family: "Mali", sans-serif; font-size: 22px; font-weight: 700; color: var(--ink); line-height: 1.42; }}
      .recap-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; }}
      .rc-card {{ background: #FFFFFF; border: 2px solid rgba(27,67,50,0.20); border-radius: 18px; padding: 18px; display: flex; flex-direction: column; gap: 8px; }}
      .rc-num {{ width: 36px; height: 36px; border-radius: 10px; background: var(--sun); color: var(--ink); border: 2px solid var(--sun-border); display: flex; align-items: center; justify-content: center; font-size: 19px; font-weight: 800; }}
      .rc-title {{ font-size: 20px; font-weight: 800; color: var(--ink); }}
      .rc-desc {{ font-size: 16px; font-weight: 600; color: #475569; line-height: 1.34; }}
      .recap-cta {{ padding: 15px 24px; border-radius: 16px; background: var(--forest); color: #FFFFFF; display: flex; align-items: center; justify-content: space-between; font-size: 19px; font-weight: 700; }}
      .recap-cta span.hl {{ color: var(--sun); font-family: "Mali", sans-serif; font-size: 22px; }}

      /* Base Speaker Stage (pip_left base; morphs cleanly via transform x/y/scale/opacity) */
      #vid-stage {{
        position: absolute; left: 48px; top: 1388px; width: 248px; height: 326px;
        border-radius: 30px; overflow: hidden;
        border: 4px solid var(--forest); outline: 4px solid var(--card);
        box-shadow: 0 18px 40px rgba(27,67,50,0.22); background: #E8E0D2; z-index: 45;
      }}
      #aroll-vid {{ position: absolute; left: 0; top: -9%; width: 100%; height: 118%; object-fit: cover; object-position: 50% 34%; }}
      .pip-badge {{ position: absolute; bottom: 9px; left: 50%; transform: translateX(-50%); padding: 4px 12px; border-radius: 999px; background: rgba(18,38,30,0.88); color: #FFFFFF; font-size: 14px; font-weight: 700; display: inline-flex; align-items: center; gap: 6px; z-index: 48; }}
      .pip-dot {{ width: 7px; height: 7px; border-radius: 50%; background: #4ADE80; }}

      .sub-host {{ z-index: 46; }}
      .sub-host.is-pip .sub-pill {{ left: 318px; top: 1478px; max-width: 626px; }}
      .sub-host.is-center .sub-pill {{ left: 50%; transform: translateX(-50%); top: 1640px; max-width: 880px; text-align: center; }}
      .sub-pill {{ position: absolute; padding: 16px 26px; border-radius: 24px; background: #12261E; border: 2.5px solid rgba(253,224,71,0.78); color: #FFFFFF; font-size: 30px; font-weight: 700; line-height: 1.34; box-shadow: 0 14px 30px rgba(15,30,38,0.24); }}
      .sub-kw {{ color: var(--sun); background: rgba(253,224,71,0.16); padding: 1px 10px; border-radius: 9px; font-weight: 800; }}

      .footer-card {{ position: absolute; left: 48px; right: 48px; bottom: 46px; height: 84px; border-radius: 22px; background: rgba(252,251,247,0.88); border: 1.8px dashed rgba(27,67,50,0.22); display: flex; align-items: center; justify-content: space-between; padding: 0 28px; z-index: 30; }}
      .fc-left {{ display: inline-flex; align-items: center; gap: 10px; font-size: 19px; font-weight: 800; color: var(--forest); }}
      .fc-left img {{ width: 24px; height: 24px; border-radius: 6px; }}
      .fc-right {{ font-family: "Mali", sans-serif; font-size: 23px; font-weight: 700; color: var(--sprout-dark); }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{dur}" data-width="1080" data-height="1920">
      <div class="bg-canvas" data-layout-ignore>
        <div class="bg-grid"></div>
        <svg class="bg-leaf" viewBox="0 0 600 600">
          <path d="M600,0 C490,70 430,180 390,310 C360,400 300,480 210,560 L600,600 Z" fill="#1B4332" opacity="0.048"/>
          <path d="M600,90 C520,160 475,260 450,370 C425,470 365,540 310,600 L600,600 Z" fill="#1B4332" opacity="0.036"/>
        </svg>
      </div>
      <div class="progress-track" data-layout-ignore><div id="prog-bar" class="progress-fill"></div></div>
      <div class="footer-card" data-layout-ignore>
        <div class="fc-left"><img src="assets/brand/emblem.png" alt="Logo" /><span>VÕ HẰNG · MẸ XANH LÁ</span></div>
        <span class="fc-right">Gỡ việc cho người nhiều vai · #vohangmexanhla</span>
      </div>

{chr(10).join(hud_clips)}

      <div id="vid-stage" data-layout-allow-overflow>
        <video id="aroll-vid" class="clip" src="assets/video/aroll.mp4" data-start="0" data-duration="{dur}" data-track-index="0" muted playsinline></video>
        <div class="pip-badge"><span class="pip-dot"></span><span>Võ Hằng</span></div>
      </div>

{chr(10).join(scene_blocks)}

{chr(10).join(cue_clips)}

      <audio id="aud-voice" src="assets/audio/voice_clean.wav" data-start="0" data-duration="{dur}" data-track-index="4" data-volume="1"></audio>
{bgm_tag}
{chr(10).join(sfx_tags)}
    </div>

    <script>
      const CUES = {json.dumps(cue_js, ensure_ascii=False)};
      const tl = gsap.timeline({{ paused: true }});
      tl.fromTo("#prog-bar", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {dur}, ease: "none" }}, 0);
{chr(10).join(all_js_lines)}
      for (const c of CUES) {{
        const sel = "#" + c.id;
        tl.fromTo(sel, {{ opacity: 0, y: 8 }}, {{ opacity: 1, y: 0, duration: 0.14, ease: "power2.out" }}, c.start);
        if (c.dur > 0.45) {{
          tl.to(sel, {{ opacity: 0, duration: 0.12, ease: "power2.in" }}, c.start + c.dur - 0.14);
        }}
      }}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
    assert "\u2014" not in doc_html, "Forbidden em-dash found in compiled HTML!"

    idx_file = build_dir / "index.html"
    hf_file = build_dir / "hyperframes.json"
    srt_file = build_dir / "phu-de.srt"

    idx_file.write_text(doc_html, encoding="utf-8")
    hf_file.write_text(
        json.dumps(
            {"name": sb["meta"].get("slug", "vohang-reel"), "width": 1080, "height": 1920, "fps": 30, "entry": "index.html"},
            indent=2,
        ),
        encoding="utf-8",
    )
    srt_file.write_text(build_srt(subtitles), encoding="utf-8")

    return {"build_dir": str(build_dir), "index_html": str(idx_file), "srt_file": str(srt_file)}


def main() -> None:
    ap = argparse.ArgumentParser(description="Compile storyboard.json into a 9:16 HyperFrames project.")
    ap.add_argument("--storyboard", required=True)
    args = ap.parse_args()

    res = compile_project(Path(args.storyboard).resolve())
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
