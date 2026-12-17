#!/usr/bin/env python3
"""Compile a 9:16 (1080x1920 @ 30fps) Hybrid Talking-Head + Real-Screen Tutorial Reel
(Maz Balanced Proportions + Vo Hang Dai Lam Moc Deep Forest Green #0D261C + Outro 2A).

Separate compiler from compile_reel_minimal_a.py (Scope-Lock Rule):
- Single continuous background-matted talking-head video (<video muted>) synced with clean WAV (<audio>).
- Pure GPU transforms (x/y/scale/clipPath/autoAlpha) for 0 StaticGuard pixel-snap errors.
- 4 scene layouts:
  1. hero_full             : Full-screen 1080x1920 talking head on real backdrop (Hook & Closing Payoff).
  2. hero_lower_card       : Speaker shifts up gently while a real screenshot card slides up below.
  3. split_screen          : Deep Forest Green (#0D261C) canvas -> Big Editorial Title (Sans + Italic Serif Gold)
                             -> Huge 920x860 real screen stage (supports real PNG, live HTML Web App, or Maz plain
                             paper prompt card + smooth Screen-Studio zoom + thin red focus ring)
                             -> Compact auto-width subtitle pill -> Compact 29% Maz-ratio speaker window below.
  4. brand_signature_outro : Mau 2A — Deep Forest Green canvas + Deep Emerald Glass signature card
                             (Logo 1 + VO HANG · ME XANH LA + DA LUU gold button + bell + Facebook/Zalo, 0% BGM).
"""
import argparse
import html
import json
import re
import shutil
import wave
from pathlib import Path

STUDIO_DIR = Path(__file__).resolve().parent.parent
RESOURCES_DIR = STUDIO_DIR / "resources"

CURSOR_SVG = (
    '<svg viewBox="0 0 36 36" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<path d="M7 4L29 16.5L18.2 19.8L13.5 30.5L7 4Z" fill="#FFFDF7" stroke="#0D261C" stroke-width="2.4" stroke-linejoin="round"/>'
    "</svg>"
)


def get_image_size(path: Path) -> tuple[int, int] | None:
    try:
        from PIL import Image

        with Image.open(path) as im:
            return im.size
    except Exception:
        return None


def esc(s: object) -> str:
    return html.escape(str(s or ""), quote=True)


def render_inline_markup(raw: str, cls: str = "sub-accent") -> str:
    """Escape text and turn [[phrase]] into styled span/em tags."""
    parts = re.split(r"(\[\[.*?\]\])", str(raw or ""))
    out = []
    for p in parts:
        if p.startswith("[[") and p.endswith("]]"):
            inner = esc(p[2:-2])
            if cls == "em":
                out.append(f"<em>{inner}</em>")
            else:
                out.append(f'<span class="{cls}">{inner}</span>')
        else:
            out.append(esc(p).replace("\n", "<br/>"))
    return "".join(out)


def strip_markup(raw: str) -> str:
    return re.sub(r"\[\[(.*?)\]\]", r"\1", str(raw or "")).replace("\n", " ")


def copy_if_needed(src: Path, dst: Path) -> None:
    if not src.exists():
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists():
        try:
            if dst.stat().st_size == src.stat().st_size:
                return
            dst.unlink()
        except OSError:
            return
    shutil.copy2(src, dst)


def format_srt_ts(sec: float) -> str:
    ms_total = max(0, int(round(sec * 1000)))
    hh = ms_total // 3600000
    rem = ms_total % 3600000
    mm = rem // 60000
    rem %= 60000
    ss = rem // 1000
    ms = rem % 1000
    return f"{hh:02d}:{mm:02d}:{ss:02d},{ms:03d}"


def ensure_minimal_sfx(sfx_dir: Path) -> None:
    import numpy as np

    sfx_dir.mkdir(parents=True, exist_ok=True)
    sr = 48000

    click_p = sfx_dir / "ui_click.wav"
    if not click_p.exists():
        n = int(0.065 * sr)
        t = np.arange(n) / sr
        sig = (np.sin(2 * np.pi * 1450 * t) * np.exp(-t * 110) + 0.4 * np.sin(2 * np.pi * 2600 * t) * np.exp(-t * 170)) * 0.28
        pcm = np.clip(np.stack([sig, sig], axis=1) * 32767, -32767, 32767).astype(np.int16)
        with wave.open(str(click_p), "wb") as wf:
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(pcm.tobytes())

    chime_p = sfx_dir / "soft_chime.wav"
    if not chime_p.exists():
        n = int(0.42 * sr)
        t = np.arange(n) / sr
        sig = (np.sin(2 * np.pi * 784 * t) * np.exp(-t * 9.5) + 0.4 * np.sin(2 * np.pi * 1174.66 * t) * np.exp(-t * 13)) * 0.20
        pcm = np.clip(np.stack([sig, sig], axis=1) * 32767, -32767, 32767).astype(np.int16)
        with wave.open(str(chime_p), "wb") as wf:
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(pcm.tobytes())

    pop_p = sfx_dir / "soft_pop.wav"
    if not pop_p.exists():
        n = int(0.095 * sr)
        t = np.arange(n) / sr
        freq = 420 + 520 * (t / 0.095)
        sig = np.sin(2 * np.pi * freq * t) * np.exp(-t * 48) * 0.24
        pcm = np.clip(np.stack([sig, sig], axis=1) * 32767, -32767, 32767).astype(np.int16)
        with wave.open(str(pop_p), "wb") as wf:
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(pcm.tobytes())

    paper_p = sfx_dir / "paper_flick.wav"
    if not paper_p.exists():
        n = int(0.20 * sr)
        t = np.arange(n) / sr
        rng = np.random.default_rng(42)
        noise = rng.normal(0.0, 1.0, n)
        # Warm mid-band organic paper tap/rustle (smoothed moving-diff filter, zero harsh sibilance)
        k_smooth = np.ones(14) / 14.0
        lp = np.convolve(noise, k_smooth, mode="same")
        k_sub = np.ones(64) / 64.0
        bp = lp - np.convolve(lp, k_sub, mode="same")
        env = np.minimum(t / 0.018, 1.0) * np.exp(-t * 20.0)
        thump = np.sin(2 * np.pi * 240 * t) * np.exp(-t * 42.0) * 0.22
        sig = (bp * env * 0.55 + thump) * 0.24
        pcm = np.clip(np.stack([sig, sig], axis=1) * 32767, -32767, 32767).astype(np.int16)
        with wave.open(str(paper_p), "wb") as wf:
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(pcm.tobytes())


def render_stage_inner(sc: dict, sid: str) -> str:
    """Render inner content of the 920x860 real-frame stage (real image, live HTML app, or Maz prompt card)."""
    ctype = sc.get("card_type", "image")
    if ctype == "live_webapp_pair":
        sheet_name = Path(sc["screen_file"]).name
        return f"""
        <div class="live-app-stage">
          <div class="phone-real">
            <div class="phone-inner">
              <div class="wa-sum">
                <div class="wa-sum-lbl">TỔNG CHI THÁNG NÀY</div>
                <div class="wa-sum-val">3.450.000 đ</div>
              </div>
              <div class="wa-card">
                <h4>Ghi nhanh khoản chi (3 giây)</h4>
                <div class="wa-lbl">Nội dung chi</div>
                <div class="wa-inp">Đi chợ sáng</div>
                <div class="wa-lbl">Số tiền (VNĐ)</div>
                <div class="wa-inp">185.000</div>
                <div class="wa-btn">Lưu vào Google Sheet</div>
              </div>
              <div class="wa-card">
                <h4>Khoản chi gần nhất</h4>
                <div class="wa-row"><span>Đi chợ sáng</span><span class="wa-amt">185.000 đ</span></div>
                <div class="wa-row"><span>Sách bài tập con</span><span class="wa-amt">120.000 đ</span></div>
              </div>
            </div>
          </div>
          <div class="sheet-real-side">
            <img src="assets/screens/{esc(sheet_name)}" alt="" />
            <div class="sheet-sync-bar"><span>Tự ghi vào Nhật Ký Chung</span><span>&rarr; Báo Cáo</span></div>
          </div>
        </div>
        """
    if ctype == "maz_prompt":
        note = esc(sc.get("prompt_note", ""))
        lead = render_inline_markup(sc.get("prompt_lead", ""), "b-ink")
        bullets = "".join(f"<p>{render_inline_markup(b, 'b-ink')}</p>" for b in sc.get("prompt_bullets", []))
        hl = esc(sc.get("prompt_highlight", ""))
        note_html = f'<p class="p-note">{note}</p>' if note else ""
        return f"""
        <div class="maz-prompt-card">
          {note_html}
          <p>{lead}</p>
          <div class="p-list">{bullets}</div>
          <div class="p-hl">{hl}</div>
        </div>
        """
    # Default: real screenshot image with optional focus ring inside zoomable camera rig
    scr = Path(sc["screen_file"]).name
    contain = sc.get("contain_mode", False)
    img_cls = "screen-img is-contain" if contain else "screen-img"
    fr = sc.get("focus_ring")
    fr_html = (
        f'<div id="{sid}-fr" class="focus-ring" style="left:{fr["left"]}px;top:{fr["top"]}px;width:{fr["width"]}px;height:{fr["height"]}px;"></div>'
        if fr
        else ""
    )
    return f'<div id="{sid}-cam" class="stage-cam"><img class="{img_cls}" src="assets/screens/{esc(scr)}" alt="" />{fr_html}</div>'


def compile_project(sb_path: Path) -> Path:
    sb = json.loads(sb_path.read_text(encoding="utf-8"))
    project_dir = sb_path.parent
    hf_dir = project_dir / "hf_build"
    assets_dir = hf_dir / "assets"
    for sub in ("fonts", "js", "brand", "screens", "video", "audio", "sfx", "bg"):
        (assets_dir / sub).mkdir(parents=True, exist_ok=True)

    for f_font in (RESOURCES_DIR / "fonts").glob("*.ttf"):
        copy_if_needed(f_font, assets_dir / "fonts" / f_font.name)
    copy_if_needed(RESOURCES_DIR / "js" / "gsap.min.js", assets_dir / "js" / "gsap.min.js")
    logo_src = RESOURCES_DIR / "brand" / "vohang-logo-circle.png"
    if not logo_src.exists():
        logo_src = RESOURCES_DIR / "brand" / "emblem.png"
    copy_if_needed(logo_src, assets_dir / "brand" / "vohang-logo-circle.png")
    logo_v2_src = RESOURCES_DIR / "brand" / "vohang-logo-circle-v2.png"
    if logo_v2_src.exists():
        copy_if_needed(logo_v2_src, assets_dir / "brand" / "vohang-logo-circle-v2.png")
    ensure_minimal_sfx(assets_dir / "sfx")

    meta = sb["meta"]
    total_dur = round(float(meta["duration_sec"]), 2)
    theme = str(meta.get("theme", "forest_dark"))
    is_stone = theme == "warm_stone"
    is_wc = theme == "watercolor_paper"
    is_light_tight = is_stone or is_wc

    wc_bg_name = ""
    if is_wc:
        wc_src = RESOURCES_DIR / "backdrops" / "paper_watercolor_sage_wash.png"
        if wc_src.exists():
            copy_if_needed(wc_src, assets_dir / "bg" / wc_src.name)
            wc_bg_name = wc_src.name

    # Speaker video
    vid_rel = meta["speaker_video_file"]
    vid_src = (project_dir / vid_rel).resolve()
    if not vid_src.exists():
        raise FileNotFoundError(f"Speaker video not found: {vid_src}")
    copy_if_needed(vid_src, assets_dir / "video" / vid_src.name)
    vid_name = vid_src.name
    vid_dur = round(float(meta.get("speaker_video_duration_sec", total_dur)), 2)

    # Room backdrop image (for seamless blurred side fill inside compact 29% speaker box)
    bg_rel = meta.get("room_bg_file", "")
    bg_name = ""
    if bg_rel:
        bg_src = (project_dir / bg_rel).resolve()
        if bg_src.exists():
            copy_if_needed(bg_src, assets_dir / "bg" / bg_src.name)
            bg_name = bg_src.name

    # Clean WAV voiceover
    vo_rel = meta["voiceover_file"]
    vo_src = (project_dir / vo_rel).resolve()
    if not vo_src.exists():
        raise FileNotFoundError(f"Voiceover not found: {vo_src}")
    copy_if_needed(vo_src, assets_dir / "audio" / vo_src.name)
    vo_name = vo_src.name

    # Copy all screen assets
    for sc in sb["scenes"]:
        for key_path in (sc.get("screen_file"), (sc.get("torn_question_card") or {}).get("image")):
            if key_path:
                s_p = (project_dir / key_path).resolve()
                if not s_p.exists():
                    raise FileNotFoundError(f"Screen asset not found: {s_p}")
                copy_if_needed(s_p, assets_dir / "screens" / s_p.name)

    scene_sections: list[str] = []
    sub_sections: list[str] = []
    sfx_tags: list[str] = []
    gsap_blocks: list[str] = []
    srt_entries: list[str] = []
    srt_idx = 1

    # Pure transform/clipPath presets for #speaker-shell (transform-origin: 50% 100%, bottom center)
    win_mode = str(meta.get("speaker_window_mode", "")).strip()
    if not win_mode:
        if is_light_tight:
            win_mode = "balanced"
        elif meta.get("speaker_window_compact", False):
            win_mode = "compact"
        else:
            win_mode = "wide"
    compact_win = win_mode in ("compact", "balanced")

    if win_mode == "balanced":
        # Balanced 700x822 portrait speaker window centered at x=190..890, y=1098..1920
        SPEAKER_MODES = {
            "hero_full": {"x": 0, "y": 0, "scale": 1.0, "autoAlpha": 1, "clipPath": "inset(0px 0px 0px 0px)", "zIndex": 4},
            "chapter_reveal": {"x": 0, "y": 0, "scale": 1.0, "autoAlpha": 1, "clipPath": "inset(0px 0px 0px 0px)", "zIndex": 4},
            "hero_lower_card": {"x": 0, "y": -90, "scale": 1.08, "autoAlpha": 1, "clipPath": "inset(0px 0px 0px 0px)", "zIndex": 4},
            "split_screen": {"x": 0, "y": 172, "scale": 0.6481, "autoAlpha": 1, "clipPath": "inset(385px 0px 266px 0px round 40px 40px 0px 0px)", "zIndex": 14},
            "screen_focus": {"x": 0, "y": 0, "scale": 1.0, "autoAlpha": 0, "clipPath": "inset(0px 0px 0px 0px)", "zIndex": 4},
            "brand_signature_outro": {"x": 0, "y": 0, "scale": 1.0, "autoAlpha": 0, "clipPath": "inset(0px 0px 0px 0px)", "zIndex": 4},
        }
    elif win_mode == "compact":
        # Compact portrait speaker window (480x564 centered at x=300..780, y=1356..1920):
        # zero side-blur wings, crisp 28px top rounded corners, chest-up framing
        SPEAKER_MODES = {
            "hero_full": {"x": 0, "y": 0, "scale": 1.0, "autoAlpha": 1, "clipPath": "inset(0px 0px 0px 0px)", "zIndex": 4},
            "chapter_reveal": {"x": 0, "y": 0, "scale": 1.0, "autoAlpha": 1, "clipPath": "inset(0px 0px 0px 0px)", "zIndex": 4},
            "hero_lower_card": {"x": 0, "y": -90, "scale": 1.08, "autoAlpha": 1, "clipPath": "inset(0px 0px 0px 0px)", "zIndex": 4},
            "split_screen": {"x": 0, "y": 118, "scale": 0.4444, "autoAlpha": 1, "clipPath": "inset(385px 0px 266px 0px round 64px 64px 0px 0px)", "zIndex": 14},
            "screen_focus": {"x": 0, "y": 0, "scale": 1.0, "autoAlpha": 0, "clipPath": "inset(0px 0px 0px 0px)", "zIndex": 4},
            "brand_signature_outro": {"x": 0, "y": 0, "scale": 1.0, "autoAlpha": 0, "clipPath": "inset(0px 0px 0px 0px)", "zIndex": 4},
        }
    else:
        # Default wide 880x564 window (Tap 3 backwards-compatible)
        SPEAKER_MODES = {
            "hero_full": {"x": 0, "y": 0, "scale": 1.0, "autoAlpha": 1, "clipPath": "inset(0px 0px 0px 0px)", "zIndex": 4},
            "chapter_reveal": {"x": 0, "y": 0, "scale": 1.0, "autoAlpha": 1, "clipPath": "inset(0px 0px 0px 0px)", "zIndex": 4},
            "hero_lower_card": {"x": 0, "y": -90, "scale": 1.08, "autoAlpha": 1, "clipPath": "inset(0px 0px 0px 0px)", "zIndex": 4},
            "split_screen": {"x": 0, "y": 90, "scale": 0.435, "autoAlpha": 1, "clipPath": "inset(416px 0px 206px 0px)", "zIndex": 14},
            "screen_focus": {"x": 0, "y": 0, "scale": 1.0, "autoAlpha": 0, "clipPath": "inset(0px 0px 0px 0px)", "zIndex": 4},
            "brand_signature_outro": {"x": 0, "y": 0, "scale": 1.0, "autoAlpha": 0, "clipPath": "inset(0px 0px 0px 0px)", "zIndex": 4},
        }

    first_mode = sb["scenes"][0].get("visual_type", "hero_full")
    ic = SPEAKER_MODES[first_mode]
    gsap_blocks.append(
        f"gsap.set('#speaker-shell', {{ transformOrigin: '50% 100%', x: {ic['x']}, y: {ic['y']}, "
        f"scale: {ic['scale']}, clipPath: '{ic['clipPath']}', autoAlpha: {ic['autoAlpha']}, zIndex: {ic['zIndex']} }});"
        f"gsap.set('#vid-speaker', {{ maskImage: 'none', webkitMaskImage: 'none' }});"
    )
    prev_mode = first_mode

    for idx_s, sc in enumerate(sb["scenes"], start=1):
        sid = f"sc{idx_s}"
        s_start = round(float(sc["start"]), 3)
        s_dur = round(float(sc["duration"]), 3)
        vtype = sc.get("visual_type", "hero_full")

        if vtype != prev_mode:
            cfg = SPEAKER_MODES[vtype]
            if vtype == "brand_signature_outro":
                gsap_blocks.append(
                    f"tl.to('#speaker-shell', {{ autoAlpha: 0, duration: 0.30, ease: 'power2.inOut' }}, {s_start:.3f});"
                )
            elif vtype in ("split_screen", "screen_focus") or prev_mode in ("split_screen", "screen_focus"):
                # Clean crisp switch between full-screen, compact split window, and speaker-hidden screen_focus
                feather = (
                    "linear-gradient(90deg, transparent 0%, black 12%, black 88%, transparent 100%)"
                    if (vtype == "split_screen" and not compact_win)
                    else "none"
                )
                gsap_blocks.append(
                    f"tl.set('#speaker-shell', {{ x: {cfg['x']}, y: {cfg['y']}, scale: {cfg['scale']}, "
                    f"clipPath: '{cfg['clipPath']}', zIndex: {cfg['zIndex']}, autoAlpha: {cfg['autoAlpha']} }}, {s_start:.3f});"
                    f"tl.set('#vid-speaker', {{ maskImage: '{feather}', webkitMaskImage: '{feather}' }}, {s_start:.3f});"
                )
            else:
                gsap_blocks.append(
                    f"tl.to('#speaker-shell', {{ x: {cfg['x']}, y: {cfg['y']}, scale: {cfg['scale']}, "
                    f"clipPath: '{cfg['clipPath']}', autoAlpha: {cfg['autoAlpha']}, duration: 0.40, ease: 'power2.inOut' }}, {max(0.0, s_start - 0.05):.3f});"
                )
            prev_mode = vtype

        sub_inline_style = ""
        if vtype == "hero_full":
            hz = sc.get("hero_zoom")
            if hz:
                zf = float(hz.get("from", 1.0))
                zt = float(hz.get("to", 1.05))
                gsap_blocks.append(
                    f"tl.fromTo('#speaker-shell', {{ scale: {zf:.3f} }}, {{ scale: {zt:.3f}, duration: {s_dur:.3f}, ease: 'none' }}, {s_start:.3f});"
                )
            pi = sc.get("punch_in")
            if pi:
                pi_at = round(s_start + float(pi.get("at_offset_sec", 3.5)), 3)
                pi_sc = float(pi.get("scale", 1.08))
                gsap_blocks.append(
                    f"tl.set('#speaker-shell', {{ scale: {pi_sc:.3f} }}, {pi_at:.3f});"
                )
            ho = sc.get("hook_overlay")
            if ho:
                ho_top = esc(ho.get("top_line", ""))
                ho_acc = esc(ho.get("accent_line", ""))
                ho_dur = round(min(s_dur, float(ho.get("duration", 4.2))), 3)
                scene_sections.append(
                    f'<section id="{sid}-hook" class="clip hook-scene" data-start="{s_start}" data-duration="{ho_dur}" data-track-index="1">'
                    f'  <div class="hook-top-scrim"></div>'
                    f'  <div id="{sid}-hook-box" class="hook-title-box">'
                    f'    <div class="hook-line-1">{ho_top}</div>'
                    f'    <div class="hook-line-2"><em>{ho_acc}</em></div>'
                    f"  </div>"
                    f"</section>"
                )
                gsap_blocks.append(
                    f"gsap.set('#{sid}-hook-box', {{ autoAlpha: 0, y: -14, scale: 0.97 }});"
                    f"tl.to('#{sid}-hook-box', {{ autoAlpha: 1, y: 0, scale: 1, duration: 0.34, ease: 'power3.out' }}, {s_start + 0.04:.3f});"
                    f"tl.to('#{sid}-hook-box', {{ autoAlpha: 0, y: -8, duration: 0.28, ease: 'power2.in' }}, {max(s_start + 0.5, s_start + ho_dur - 0.30):.3f});"
                )
            tqc = sc.get("torn_question_card")
            if tqc and tqc.get("image"):
                tq_img = Path(tqc["image"]).name
                tq_at = round(s_start + float(tqc.get("at_offset_sec", 1.2)), 3)
                tq_dur = round(min(s_start + s_dur - tq_at, float(tqc.get("duration", s_dur))), 3)
                tq_top = int(tqc.get("top_px", 104))
                scene_sections.append(
                    f'<section id="{sid}-tqc" class="clip tqc-scene" data-start="{tq_at}" data-duration="{tq_dur}" data-track-index="1">'
                    f'  <div id="{sid}-tqc-card" class="torn-q-card" style="top:{tq_top}px;">'
                    f'    <img src="assets/screens/{esc(tq_img)}" alt="" />'
                    f"  </div>"
                    f"</section>"
                )
                gsap_blocks.append(
                    f"gsap.set('#{sid}-tqc-card', {{ autoAlpha: 0, y: -22, scale: 0.92, rotation: -2.2 }});"
                    f"tl.to('#{sid}-tqc-card', {{ autoAlpha: 1, y: 0, scale: 1, rotation: 0, duration: 0.36, ease: 'back.out(1.25)' }}, {tq_at + 0.02:.3f});"
                )
                sfx_tags.append(
                    f'<audio id="sfx-{len(sfx_tags)+1}" src="assets/sfx/paper_flick.wav" data-start="{tq_at + 0.02:.2f}" data-duration="0.20" data-track-index="5" data-volume="0.58"></audio>'
                )

        elif vtype == "chapter_reveal":
            # L2 Maz Chapter Reveal: full talking head + bold chapter banner above head + compact preview card below neck
            ch_num = esc(sc.get("chapter_num", ""))
            ch_title = render_inline_markup(sc.get("editorial_title", ""), "em")
            ch_scr = Path(sc["screen_file"]).name if sc.get("screen_file") else ""
            ch_card_html = (
                f'<div id="{sid}-chcard" class="chapter-preview-card"><img src="assets/screens/{esc(ch_scr)}" alt="" /></div>'
                if ch_scr
                else ""
            )
            ch_pill_html = f'<div class="chapter-num-pill">{ch_num}</div>' if ch_num else ""
            scene_sections.append(
                f'<section id="{sid}" class="clip chapter-scene" data-start="{s_start}" data-duration="{s_dur}" data-track-index="1">'
                f'  <div class="hook-top-scrim"></div>'
                f'  <div id="{sid}-chbox" class="chapter-header-box">'
                f"    {ch_pill_html}"
                f'    <div class="chapter-title">{ch_title}</div>'
                f"  </div>"
                f"  {ch_card_html}"
                f"</section>"
            )
            gsap_blocks.append(
                f"gsap.set('#{sid}-chbox', {{ autoAlpha: 0, y: -14, scale: 0.96 }});"
                f"tl.to('#{sid}-chbox', {{ autoAlpha: 1, y: 0, scale: 1, duration: 0.30, ease: 'back.out(1.2)' }}, {s_start + 0.04:.3f});"
            )
            if ch_scr:
                gsap_blocks.append(
                    f"gsap.set('#{sid}-chcard', {{ autoAlpha: 0, y: 28, scale: 0.95 }});"
                    f"tl.to('#{sid}-chcard', {{ autoAlpha: 1, y: 0, scale: 1, duration: 0.34, ease: 'power3.out' }}, {s_start + 0.14:.3f});"
                )
            sfx_tags.append(
                f'<audio id="sfx-{len(sfx_tags)+1}" src="assets/sfx/soft_pop.wav" data-start="{s_start + 0.06:.2f}" data-duration="0.095" data-track-index="{5 + (idx_s % 2)}" data-volume="0.46"></audio>'
            )

        elif vtype == "hero_lower_card":
            scr = Path(sc["screen_file"]).name
            fr = sc.get("focus_ring")
            fr_html = (
                f'<div class="focus-ring" style="left:{fr["left"]}px;top:{fr["top"]}px;width:{fr["width"]}px;height:{fr["height"]}px;"></div>'
                if fr
                else ""
            )
            scene_sections.append(
                f'<section id="{sid}" class="clip" data-start="{s_start}" data-duration="{s_dur}" data-track-index="1">'
                f'  <div id="{sid}-lcard" class="lower-real-card">'
                f'    <img src="assets/screens/{esc(scr)}" alt="" />{fr_html}'
                f"  </div>"
                f"</section>"
            )
            gsap_blocks.append(
                f"gsap.set('#{sid}-lcard', {{ autoAlpha: 0, y: 34, scale: 0.97 }});"
                f"tl.to('#{sid}-lcard', {{ autoAlpha: 1, y: 0, scale: 1, duration: 0.40, ease: 'power3.out' }}, {s_start + 0.06:.3f});"
            )
            sfx_tags.append(
                f'<audio id="sfx-{len(sfx_tags)+1}" src="assets/sfx/ui_click.wav" data-start="{s_start + 0.08:.2f}" data-duration="0.065" data-track-index="5" data-volume="0.45"></audio>'
            )

        elif vtype in ("split_screen", "screen_focus"):
            is_focus = vtype == "screen_focus"
            step_badge = esc(sc.get("step_badge", ""))
            title_html = render_inline_markup(sc.get("editorial_title", ""), "em")
            inner_html = render_stage_inner(sc, sid)
            demo_badge = esc(sc.get("demo_badge", ""))

            # Optional guided cursor click inside stage (E4 Cursor Guide)
            cc = sc.get("cursor_click")
            cursor_html = ""
            if cc:
                cx = int(cc.get("x", 480))
                cy = int(cc.get("y", 480))
                cursor_html = (
                    f'<div id="{sid}-srip" class="stage-ripple" style="left:{cx}px;top:{cy}px;"></div>'
                    f'<div id="{sid}-scur" class="stage-cursor">{CURSOR_SVG}</div>'
                )

            if is_light_tight:
                # Warm Stone / Watercolor Paper zero-AI minimalist tight-fit layout
                canvas_cls = "wc-canvas" if is_wc else "stone-canvas"
                ctype = sc.get("card_type", "image")
                img_dims = None
                if ctype == "image" and sc.get("screen_file"):
                    img_dims = get_image_size((project_dir / sc["screen_file"]).resolve())

                if is_focus:
                    max_w, max_h = 996, 760
                    if ctype == "image":
                        iw, ih = img_dims if img_dims else (817, 457)
                        sf = min(max_w / iw, max_h / ih)
                        bw, bh = int(round(iw * sf)), int(round(ih * sf))
                    else:
                        bw, bh = 996, 600
                    bl = (1080 - bw) // 2
                    if bh <= 600:
                        tag_top = 216
                        title_top_px = 266 if step_badge else 244
                        bt = 468
                    else:
                        tag_top = 136
                        title_top_px = 184 if step_badge else 166
                        bt = 382
                    sub_top_px = bt + bh + 44
                    sub_inline_style = f' style="top:{sub_top_px}px;"'
                    meta_txt = esc(sc.get("focus_meta", ""))
                    focus_meta_html = (
                        f'<div class="stone-focus-meta" style="top:{sub_top_px + 132}px;">{meta_txt}</div>'
                        if meta_txt
                        else ""
                    )
                    speaker_layers = ""
                    stage_cls = "focus-stage stone-tight-stage" + (" is-seamless-paper" if sc.get("seamless_paper") else "")
                    scene_cls = "clip focus-scene"
                else:
                    max_w, max_h = 972, 594
                    slot_top = 354
                    if ctype == "image":
                        iw, ih = img_dims if img_dims else (817, 457)
                        sf = min(max_w / iw, max_h / ih)
                        bw, bh = int(round(iw * sf)), int(round(ih * sf))
                    else:
                        bw, bh = 972, 556
                    bl = (1080 - bw) // 2
                    bt = slot_top + (max_h - bh) // 2
                    tag_top = 122
                    title_top_px = 166 if step_badge else 154
                    focus_meta_html = ""
                    win_frame_cls = (
                        "speaker-window-frame is-balanced"
                        if win_mode == "balanced"
                        else ("speaker-window-frame is-compact" if win_mode == "compact" else "speaker-window-frame")
                    )
                    speaker_layers = f'<div class="{win_frame_cls}"></div>'
                    stage_cls = "real-frame stone-tight-stage" + (" is-seamless-paper" if sc.get("seamless_paper") else "")
                    scene_cls = "clip split-scene"

                badge_html = (
                    f'<div class="stone-step-tag" style="top:{tag_top}px;">{step_badge}</div>'
                    if step_badge
                    else ""
                )
                title_top = f"{title_top_px}px"
                stage_style = f' style="left:{bl}px;top:{bt}px;width:{bw}px;height:{bh}px;"'
                demo_cap_html = (
                    f'<div class="stone-demo-cap" style="top:{bt - 34}px;right:{1080 - (bl + bw) + 4}px;">{demo_badge}</div>'
                    if demo_badge
                    else ""
                )
                scene_sections.append(
                    f'<section id="{sid}" class="{scene_cls}" data-start="{s_start}" data-duration="{s_dur}" data-track-index="1">'
                    f'  <div class="{canvas_cls}"></div>'
                    f"  {badge_html}"
                    f'  <div id="{sid}-ttl" class="ed-title" style="top:{title_top};">{title_html}</div>'
                    f"  {demo_cap_html}"
                    f'  <div id="{sid}-stage" class="{stage_cls}"{stage_style}>{inner_html}{cursor_html}</div>'
                    f"  {focus_meta_html}"
                    f"  {speaker_layers}"
                    f"</section>"
                )
            else:
                badge_cls = "ed-step-pill is-focus" if is_focus else "ed-step-pill"
                badge_html = f'<div class="{badge_cls}"><span><i class="ed-dot"></i>{step_badge}</span></div>' if step_badge else ""
                if is_focus:
                    title_top = "194px" if step_badge else "166px"
                else:
                    title_top = "174px" if step_badge else "148px"
                contain_cls = " contain-mode" if sc.get("contain_mode", False) else ""
                demo_html = f'<div class="demo-tag">{demo_badge}</div>' if demo_badge else ""

                if is_focus:
                    speaker_layers = ""
                    stage_cls = f"focus-stage{contain_cls}"
                    scene_cls = "clip focus-scene"
                else:
                    sb_bg_html = (
                        f'<div class="speaker-window-bg"><img class="sb-bg" src="assets/bg/{esc(bg_name)}" alt="" /></div>'
                        if (bg_name and not compact_win)
                        else ('' if compact_win else '<div class="speaker-window-bg"></div>')
                    )
                    win_frame_cls = (
                        "speaker-window-frame is-balanced"
                        if win_mode == "balanced"
                        else ("speaker-window-frame is-compact" if win_mode == "compact" else "speaker-window-frame")
                    )
                    speaker_layers = f'{sb_bg_html}<div class="{win_frame_cls}"></div>'
                    stage_cls = f"real-frame{contain_cls}"
                    scene_cls = "clip split-scene"

                scene_sections.append(
                    f'<section id="{sid}" class="{scene_cls}" data-start="{s_start}" data-duration="{s_dur}" data-track-index="1">'
                    f'  <div class="forest-canvas"></div>'
                    f'  <div class="forest-grid"></div>'
                    f"  {badge_html}"
                    f'  <div id="{sid}-ttl" class="ed-title" style="top:{title_top};">{title_html}</div>'
                    f'  <div id="{sid}-stage" class="{stage_cls}">{inner_html}{demo_html}{cursor_html}</div>'
                    f"  {speaker_layers}"
                    f"</section>"
                )
            gsap_blocks.append(
                f"gsap.set('#{sid}-ttl', {{ autoAlpha: 0, y: -8 }});"
                f"gsap.set('#{sid}-stage', {{ autoAlpha: 0, y: 14, scale: 0.985 }});"
                f"tl.to('#{sid}-ttl', {{ autoAlpha: 1, y: 0, duration: 0.28, ease: 'power2.out' }}, {s_start:.3f});"
                f"tl.to('#{sid}-stage', {{ autoAlpha: 1, y: 0, scale: 1, duration: 0.32, ease: 'power2.out' }}, {s_start:.3f});"
            )

            # Smooth Screen-Studio Zoom inside stage
            z = sc.get("zoom")
            if z and sc.get("card_type", "image") == "image":
                z_sc = float(z.get("scale", 1.35))
                z_orig = str(z.get("origin", "50% 50%"))
                z_at = round(s_start + float(z.get("at_offset_sec", 0.75)), 3)
                gsap_blocks.append(
                    f"gsap.set('#{sid}-cam', {{ transformOrigin: '{z_orig}', scale: 1 }});"
                    f"tl.to('#{sid}-cam', {{ scale: {z_sc:.3f}, duration: 0.72, ease: 'power2.inOut' }}, {z_at:.3f});"
                )
            if sc.get("focus_ring"):
                gsap_blocks.append(
                    f"gsap.set('#{sid}-fr', {{ autoAlpha: 0, scale: 0.96 }});"
                    f"tl.to('#{sid}-fr', {{ autoAlpha: 1, scale: 1, duration: 0.28, ease: 'power2.out' }}, {s_start + 0.35:.3f});"
                )
            if cc:
                cx = int(cc.get("x", 480))
                cy = int(cc.get("y", 480))
                c_at = round(s_start + float(cc.get("at_offset_sec", 1.15)), 3)
                gsap_blocks.append(
                    f"gsap.set('#{sid}-scur', {{ autoAlpha: 0, x: {cx + 140}, y: {cy + 120} }});"
                    f"gsap.set('#{sid}-srip', {{ autoAlpha: 0, scale: 0.35 }});"
                    f"tl.to('#{sid}-scur', {{ autoAlpha: 1, duration: 0.14 }}, {max(s_start + 0.1, c_at - 0.48):.3f});"
                    f"tl.to('#{sid}-scur', {{ x: {cx}, y: {cy}, duration: 0.44, ease: 'power2.inOut' }}, {max(s_start + 0.12, c_at - 0.45):.3f});"
                    f"tl.to('#{sid}-srip', {{ autoAlpha: 0.92, scale: 1.45, duration: 0.24, ease: 'power2.out' }}, {c_at:.3f});"
                    f"tl.to('#{sid}-srip', {{ autoAlpha: 0, duration: 0.20 }}, {c_at + 0.26:.3f});"
                    f"tl.to('#{sid}-scur', {{ autoAlpha: 0, duration: 0.24 }}, {min(s_start + s_dur - 0.15, c_at + 0.95):.3f});"
                )
                sfx_tags.append(
                    f'<audio id="sfx-{len(sfx_tags)+1}" src="assets/sfx/ui_click.wav" data-start="{c_at:.2f}" data-duration="0.065" data-track-index="{5 + ((idx_s + 1) % 2)}" data-volume="0.52"></audio>'
                )
            if sc.get("click_sfx", True):
                req_sfx = sc.get("sfx_type", "")
                if req_sfx == "paper_flick":
                    sfx_file, sfx_dur, sfx_vol = "paper_flick.wav", "0.20", "0.56"
                else:
                    sfx_file = "soft_pop.wav" if is_focus else "ui_click.wav"
                    sfx_dur = "0.095" if is_focus else "0.065"
                    sfx_vol = "0.46"
                sfx_tags.append(
                    f'<audio id="sfx-{len(sfx_tags)+1}" src="assets/sfx/{sfx_file}" data-start="{s_start + 0.10:.2f}" data-duration="{sfx_dur}" data-track-index="{5 + (idx_s % 2)}" data-volume="{sfx_vol}"></audio>'
                )

        elif vtype == "brand_signature_outro":
            sig_save = esc(sc.get("save_label", "LƯU VIDEO"))
            sig_saved = esc(sc.get("saved_label", "ĐÃ LƯU"))
            t_glide = round(s_start + 0.90, 3)
            t_text = round(s_start + 1.40, 3)
            t_click = round(s_start + 2.55, 3)
            t_bell = round(s_start + 3.30, 3)
            sfx_tags.append(f'<audio id="sfx-{len(sfx_tags)+1}" src="assets/sfx/soft_chime.wav" data-start="{s_start + 0.12:.2f}" data-duration="0.42" data-track-index="5" data-volume="0.50"></audio>')
            sfx_tags.append(f'<audio id="sfx-{len(sfx_tags)+1}" src="assets/sfx/ui_click.wav" data-start="{t_click:.2f}" data-duration="0.065" data-track-index="6" data-volume="0.55"></audio>')
            if is_wc:
                # Official Watercolor 2 (300gsm Cold-Press Sage Wash) Vertical 9:16 Signature Outro + New Circle Logo + byvohang.com
                logo_file = "vohang-logo-circle-v2.png" if (assets_dir / "brand" / "vohang-logo-circle-v2.png").exists() else "vohang-logo-circle.png"
                domain_txt = esc(sc.get("domain", "byvohang.com"))
                t_wc_click = round(s_start + 2.40, 3)
                t_wc_bell = round(s_start + 3.15, 3)
                sfx_tags[-1] = f'<audio id="sfx-{len(sfx_tags)}" src="assets/sfx/ui_click.wav" data-start="{t_wc_click:.2f}" data-duration="0.065" data-track-index="6" data-volume="0.55"></audio>'
                scene_sections.append(
                    f'<section id="{sid}" class="clip outro-scene" data-start="{s_start}" data-duration="{s_dur}" data-track-index="1">'
                    f'  <div class="wc-canvas"></div>'
                    f'  <div class="wc-outro-frame"></div>'
                    f'  <div class="wc-vo-stack">'
                    f'    <div id="{sid}-logo" class="wc-vo-logo"><img src="assets/brand/{logo_file}" alt="Logo" /></div>'
                    f'    <div id="{sid}-name" class="wc-vo-name">Võ Hằng</div>'
                    f'    <div id="{sid}-subname" class="wc-vo-subname">MẸ XANH LÁ</div>'
                    f'    <div id="{sid}-line" class="wc-vo-rule"></div>'
                    f'    <div id="{sid}-acts" class="wc-vo-actions">'
                    f'      <div class="wc-btn-wrap">'
                    f'        <div id="{sid}-btn-idle" class="wc-btn">{sig_save}</div>'
                    f'        <div id="{sid}-btn-done" class="wc-btn is-saved">{sig_saved}</div>'
                    f"      </div>"
                    f'      <svg id="{sid}-bell" class="wc-vo-bell" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.73 21a2 2 0 0 1-3.46 0"/></svg>'
                    f'      <span class="wc-vo-ico"><svg viewBox="0 0 24 24" width="19" height="19" fill="currentColor"><path d="M14 13.5h2.5l1-4H14v-2c0-1.03 0-2 2-2h1.5V2.14c-.326-.043-1.557-.14-2.857-.14C11.928 2 10 3.657 10 6.7v2.8H7v4h3V22h4v-8.5z"/></svg></span>'
                    f'      <span class="wc-vo-ico"><span class="wc-zalo-txt">Zalo</span></span>'
                    f"    </div>"
                    f'    <div id="{sid}-dom" class="wc-vo-domain">{domain_txt}</div>'
                    f"  </div>"
                    f'  <div id="{sid}-rip" class="ui-ripple" style="left:454px;top:922px;"></div>'
                    f'  <div id="{sid}-cur" class="ui-cursor">{CURSOR_SVG}</div>'
                    f"</section>"
                )
                gsap_blocks.append(
                    f"gsap.set('#{sid}-logo', {{ autoAlpha: 0, scale: 0.78 }});"
                    f"gsap.set('#{sid}-name', {{ autoAlpha: 0, y: 10 }});"
                    f"gsap.set('#{sid}-subname', {{ autoAlpha: 0, y: 8 }});"
                    f"gsap.set('#{sid}-line', {{ scaleX: 0, transformOrigin: '50% 50%' }});"
                    f"gsap.set('#{sid}-acts', {{ autoAlpha: 0, y: 10 }});"
                    f"gsap.set('#{sid}-dom', {{ autoAlpha: 0, y: 6 }});"
                    f"gsap.set('#{sid}-btn-done', {{ autoAlpha: 0 }});"
                    f"gsap.set('#{sid}-cur', {{ autoAlpha: 0, x: 640, y: 1060 }});"
                    f"gsap.set('#{sid}-rip', {{ autoAlpha: 0, scale: 0.35 }});"
                    f"tl.to('#{sid}-logo', {{ autoAlpha: 1, scale: 1, duration: 0.50, ease: 'power3.out' }}, {s_start + 0.06:.3f});"
                    f"tl.to('#{sid}-name', {{ autoAlpha: 1, y: 0, duration: 0.38, ease: 'power2.out' }}, {s_start + 0.50:.3f});"
                    f"tl.to('#{sid}-subname', {{ autoAlpha: 1, y: 0, duration: 0.32, ease: 'power2.out' }}, {s_start + 0.68:.3f});"
                    f"tl.to('#{sid}-line', {{ scaleX: 1, duration: 0.34, ease: 'power2.out' }}, {s_start + 0.85:.3f});"
                    f"tl.to('#{sid}-acts', {{ autoAlpha: 1, y: 0, duration: 0.36, ease: 'power2.out' }}, {s_start + 1.00:.3f});"
                    f"tl.to('#{sid}-dom', {{ autoAlpha: 1, y: 0, duration: 0.32, ease: 'power2.out' }}, {s_start + 1.18:.3f});"
                    f"tl.to('#{sid}-cur', {{ autoAlpha: 1, duration: 0.14 }}, {t_wc_click - 0.46:.3f});"
                    f"tl.to('#{sid}-cur', {{ x: 454, y: 922, duration: 0.42, ease: 'power2.inOut' }}, {t_wc_click - 0.43:.3f});"
                    f"tl.to('#{sid}-rip', {{ autoAlpha: 0.88, scale: 1.45, duration: 0.24, ease: 'power2.out' }}, {t_wc_click:.3f});"
                    f"tl.to('#{sid}-rip', {{ autoAlpha: 0, duration: 0.18 }}, {t_wc_click + 0.26:.3f});"
                    f"tl.to('#{sid}-btn-idle', {{ autoAlpha: 0, duration: 0.14 }}, {t_wc_click + 0.04:.3f});"
                    f"tl.to('#{sid}-btn-done', {{ autoAlpha: 1, duration: 0.16 }}, {t_wc_click + 0.04:.3f});"
                    f"tl.to('#{sid}-cur', {{ x: 581, y: 922, duration: 0.34, ease: 'power2.inOut' }}, {t_wc_bell - 0.36:.3f});"
                    f"tl.to('#{sid}-bell', {{ rotation: -16, duration: 0.10, yoyo: true, repeat: 3, transformOrigin: '50% 15%' }}, {t_wc_bell:.3f});"
                    f"tl.to('#{sid}-cur', {{ autoAlpha: 0, y: 970, duration: 0.28 }}, {t_wc_bell + 0.55:.3f});"
                )
            elif is_stone:
                # Cách 3A: Minimalist Warm Stone (#E4DDD0) + Kem Sua Gao Card + Original Ink Circle Logo (0 grid, 0 watermark)
                scene_sections.append(
                    f'<section id="{sid}" class="clip outro-scene" data-start="{s_start}" data-duration="{s_dur}" data-track-index="1">'
                    f'  <div class="stone-canvas"></div>'
                    f'  <div class="sig-stage">'
                    f'    <div id="{sid}-pill" class="sig-pill-2a">'
                    f'      <div class="sig-pill-inner">'
                    f'        <div id="{sid}-name" class="sig-name-2a">VÕ HẰNG &middot; <span>MẸ XANH LÁ</span></div>'
                    f'        <div id="{sid}-line" class="sig-line-2a"></div>'
                    f'        <div id="{sid}-acts" class="sig-actions-2a">'
                    f'          <div class="sig-btn-wrap">'
                    f'            <div id="{sid}-btn-idle" class="sig-btn-2a">{sig_save}</div>'
                    f'            <div id="{sid}-btn-done" class="sig-btn-2a is-saved">{sig_saved}</div>'
                    f"          </div>"
                    f'          <svg id="{sid}-bell" class="sig-ico-2a" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.73 21a2 2 0 0 1-3.46 0"/></svg>'
                    f'          <span class="sig-sep-2a"></span>'
                    f'          <div class="sig-socials">'
                    f'            <span class="sig-soc-2a"><svg viewBox="0 0 24 24" width="19" height="19" fill="currentColor"><path d="M14 13.5h2.5l1-4H14v-2c0-1.03 0-2 2-2h1.5V2.14c-.326-.043-1.557-.14-2.857-.14C11.928 2 10 3.657 10 6.7v2.8H7v4h3V22h4v-8.5z"/></svg></span>'
                    f'            <span class="sig-soc-2a"><span class="sig-zalo-txt">Zalo</span></span>'
                    f"          </div>"
                    f"        </div>"
                    f"      </div>"
                    f"    </div>"
                    f'    <div id="{sid}-logo" class="sig-logo-wrap">'
                    f'      <div class="sig-avatar"><img src="assets/brand/vohang-logo-circle.png" alt="Logo" /></div>'
                    f"    </div>"
                    f'    <div id="{sid}-rip" class="ui-ripple" style="left:456px;top:874px;"></div>'
                    f'    <div id="{sid}-cur" class="ui-cursor">{CURSOR_SVG}</div>'
                    f"  </div>"
                    f"</section>"
                )
                gsap_blocks.append(
                    f"gsap.set('#{sid}-logo', {{ autoAlpha: 0, scale: 0.72, x: 0, y: 0 }});"
                    f"gsap.set('#{sid}-pill', {{ autoAlpha: 0, scaleX: 0.20, transformOrigin: '0% 50%' }});"
                    f"gsap.set('#{sid}-line', {{ scaleX: 0, transformOrigin: '0% 50%' }});"
                    f"gsap.set('#{sid}-name', {{ autoAlpha: 0, x: -12 }});"
                    f"gsap.set('#{sid}-acts', {{ autoAlpha: 0, y: 6 }});"
                    f"gsap.set('#{sid}-btn-done', {{ autoAlpha: 0 }});"
                    f"gsap.set('#{sid}-cur', {{ autoAlpha: 0, x: 640, y: 1020 }});"
                    f"gsap.set('#{sid}-rip', {{ autoAlpha: 0, scale: 0.35 }});"
                    f"tl.to('#{sid}-logo', {{ autoAlpha: 1, scale: 1, duration: 0.52, ease: 'power3.out' }}, {s_start + 0.04:.3f});"
                    f"tl.to('#{sid}-logo', {{ x: -332, y: 0, scale: 0.62, duration: 0.56, ease: 'power3.inOut' }}, {t_glide:.3f});"
                    f"tl.to('#{sid}-pill', {{ autoAlpha: 1, scaleX: 1, duration: 0.52, ease: 'power3.out' }}, {t_glide + 0.08:.3f});"
                    f"tl.to('#{sid}-line', {{ scaleX: 1, duration: 0.38, ease: 'power2.out' }}, {t_text:.3f});"
                    f"tl.to('#{sid}-name', {{ autoAlpha: 1, x: 0, duration: 0.36, ease: 'power2.out' }}, {t_text + 0.06:.3f});"
                    f"tl.to('#{sid}-acts', {{ autoAlpha: 1, y: 0, duration: 0.32, ease: 'power2.out' }}, {t_text + 0.16:.3f});"
                    f"tl.to('#{sid}-cur', {{ autoAlpha: 1, duration: 0.14 }}, {t_click - 0.46:.3f});"
                    f"tl.to('#{sid}-cur', {{ x: 456, y: 874, duration: 0.42, ease: 'power2.inOut' }}, {t_click - 0.43:.3f});"
                    f"tl.to('#{sid}-rip', {{ autoAlpha: 0.85, scale: 1.4, duration: 0.24, ease: 'power2.out' }}, {t_click:.3f});"
                    f"tl.to('#{sid}-rip', {{ autoAlpha: 0, duration: 0.18 }}, {t_click + 0.26:.3f});"
                    f"tl.to('#{sid}-btn-idle', {{ autoAlpha: 0, duration: 0.14 }}, {t_click + 0.04:.3f});"
                    f"tl.to('#{sid}-btn-done', {{ autoAlpha: 1, duration: 0.16 }}, {t_click + 0.04:.3f});"
                    f"tl.to('#{sid}-cur', {{ x: 586, y: 874, duration: 0.36, ease: 'power2.inOut' }}, {t_bell - 0.38:.3f});"
                    f"tl.to('#{sid}-bell', {{ rotation: -16, duration: 0.10, yoyo: true, repeat: 3, transformOrigin: '50% 15%' }}, {t_bell:.3f});"
                    f"tl.to('#{sid}-cur', {{ autoAlpha: 0, y: 920, duration: 0.28 }}, {t_bell + 0.55:.3f});"
                )
            else:
                # MẪU 2A LOCKED: Deep Forest Green + Deep Emerald Glass Card + Cream & Morning-Sun Gold!
                scene_sections.append(
                    f'<section id="{sid}" class="clip outro-scene" data-start="{s_start}" data-duration="{s_dur}" data-track-index="1">'
                    f'  <div class="forest-canvas"></div>'
                    f'  <div class="forest-grid"></div>'
                    f'  <div class="sig-stage">'
                    f'    <div id="{sid}-wm" class="sig-wm-bg">'
                    f'      <div class="sig-wm-row">VÕ HẰNG &middot; MẸ XANH LÁ &middot; VÕ HẰNG</div>'
                    f'      <div class="sig-wm-row is-mid">VÕ HẰNG &middot; MẸ XANH LÁ &middot; VÕ HẰNG</div>'
                    f'      <div class="sig-wm-row">VÕ HẰNG &middot; MẸ XANH LÁ &middot; VÕ HẰNG</div>'
                    f"    </div>"
                    f'    <div id="{sid}-pill" class="sig-pill-2a">'
                    f'      <div class="sig-pill-inner">'
                    f'        <div id="{sid}-name" class="sig-name-2a">VÕ HẰNG &middot; <span>MẸ XANH LÁ</span></div>'
                    f'        <div id="{sid}-line" class="sig-line-2a"></div>'
                    f'        <div id="{sid}-acts" class="sig-actions-2a">'
                    f'          <div class="sig-btn-wrap">'
                    f'            <div id="{sid}-btn-idle" class="sig-btn-2a">{sig_save}</div>'
                    f'            <div id="{sid}-btn-done" class="sig-btn-2a is-saved">{sig_saved}</div>'
                    f"          </div>"
                    f'          <svg id="{sid}-bell" class="sig-ico-2a" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.73 21a2 2 0 0 1-3.46 0"/></svg>'
                    f'          <span class="sig-sep-2a"></span>'
                    f'          <div class="sig-socials">'
                    f'            <span class="sig-soc-2a"><svg viewBox="0 0 24 24" width="19" height="19" fill="currentColor"><path d="M14 13.5h2.5l1-4H14v-2c0-1.03 0-2 2-2h1.5V2.14c-.326-.043-1.557-.14-2.857-.14C11.928 2 10 3.657 10 6.7v2.8H7v4h3V22h4v-8.5z"/></svg></span>'
                    f'            <span class="sig-soc-2a"><span class="sig-zalo-txt">Zalo</span></span>'
                    f"          </div>"
                    f"        </div>"
                    f"      </div>"
                    f"    </div>"
                    f'    <div id="{sid}-logo" class="sig-logo-wrap">'
                    f'      <svg class="sig-ring-svg" viewBox="0 0 320 320">'
                    f'        <circle cx="160" cy="160" r="150" fill="none" stroke="#F7C97E" stroke-width="4.5" stroke-dasharray="80 22 36 22"/>'
                    f"      </svg>"
                    f'      <div class="sig-avatar"><img src="assets/brand/vohang-logo-circle.png" alt="Logo" /></div>'
                    f"    </div>"
                    f'    <div id="{sid}-rip" class="ui-ripple" style="left:456px;top:874px;"></div>'
                    f'    <div id="{sid}-cur" class="ui-cursor">{CURSOR_SVG}</div>'
                    f"  </div>"
                    f"</section>"
                )
                gsap_blocks.append(
                    f"gsap.set('#{sid}-wm', {{ autoAlpha: 0, scale: 1.02 }});"
                    f"gsap.set('#{sid}-logo', {{ autoAlpha: 0, scale: 0.48, rotation: -150, x: 0, y: 0 }});"
                    f"gsap.set('#{sid}-logo .sig-ring-svg', {{ rotation: 0, transformOrigin: '50% 50%' }});"
                    f"gsap.set('#{sid}-pill', {{ autoAlpha: 0, scaleX: 0.16, transformOrigin: '0% 50%' }});"
                    f"gsap.set('#{sid}-line', {{ scaleX: 0, transformOrigin: '0% 50%' }});"
                    f"gsap.set('#{sid}-name', {{ autoAlpha: 0, x: -14 }});"
                    f"gsap.set('#{sid}-acts', {{ autoAlpha: 0, y: 6 }});"
                    f"gsap.set('#{sid}-btn-done', {{ autoAlpha: 0 }});"
                    f"gsap.set('#{sid}-cur', {{ autoAlpha: 0, x: 640, y: 1020 }});"
                    f"gsap.set('#{sid}-rip', {{ autoAlpha: 0, scale: 0.35 }});"
                    f"tl.to('#{sid}-wm', {{ autoAlpha: 1, scale: 1, duration: 0.55, ease: 'power2.out' }}, {s_start:.3f});"
                    f"tl.to('#{sid}-logo', {{ autoAlpha: 1, scale: 1, rotation: 0, duration: 0.70, ease: 'back.out(1.3)' }}, {s_start + 0.05:.3f});"
                    f"tl.to('#{sid}-logo .sig-ring-svg', {{ rotation: 180, duration: {max(2.0, s_dur - 0.2):.2f}, ease: 'none' }}, {s_start:.3f});"
                    f"tl.to('#{sid}-logo', {{ x: -292, y: 0, scale: 0.62, duration: 0.60, ease: 'power3.inOut' }}, {t_glide:.3f});"
                    f"tl.to('#{sid}-pill', {{ autoAlpha: 1, scaleX: 1, duration: 0.56, ease: 'power3.out' }}, {t_glide + 0.08:.3f});"
                    f"tl.to('#{sid}-line', {{ scaleX: 1, duration: 0.40, ease: 'power2.out' }}, {t_text:.3f});"
                    f"tl.to('#{sid}-name', {{ autoAlpha: 1, x: 0, duration: 0.38, ease: 'power2.out' }}, {t_text + 0.06:.3f});"
                    f"tl.to('#{sid}-acts', {{ autoAlpha: 1, y: 0, duration: 0.32, ease: 'power2.out' }}, {t_text + 0.18:.3f});"
                    f"tl.to('#{sid}-cur', {{ autoAlpha: 1, duration: 0.14 }}, {t_click - 0.46:.3f});"
                    f"tl.to('#{sid}-cur', {{ x: 456, y: 874, duration: 0.42, ease: 'power2.inOut' }}, {t_click - 0.43:.3f});"
                    f"tl.to('#{sid}-rip', {{ autoAlpha: 0.9, scale: 1.4, duration: 0.24, ease: 'power2.out' }}, {t_click:.3f});"
                    f"tl.to('#{sid}-rip', {{ autoAlpha: 0, duration: 0.18 }}, {t_click + 0.26:.3f});"
                    f"tl.to('#{sid}-btn-idle', {{ autoAlpha: 0, duration: 0.14 }}, {t_click + 0.04:.3f});"
                    f"tl.to('#{sid}-btn-done', {{ autoAlpha: 1, duration: 0.16 }}, {t_click + 0.04:.3f});"
                    f"tl.to('#{sid}-cur', {{ x: 586, y: 874, duration: 0.36, ease: 'power2.inOut' }}, {t_bell - 0.38:.3f});"
                    f"tl.to('#{sid}-bell', {{ rotation: -18, duration: 0.10, yoyo: true, repeat: 3, transformOrigin: '50% 15%' }}, {t_bell:.3f});"
                    f"tl.to('#{sid}-cur', {{ autoAlpha: 0, y: 920, duration: 0.28 }}, {t_bell + 0.55:.3f});"
                )

        # Compact auto-width subtitles positioned cleanly per scene mode
        sub_pos_cls = {
            "hero_full": "sub-pos-hero-compact" if compact_win else "sub-pos-hero",
            "chapter_reveal": "sub-pos-hero-compact" if compact_win else "sub-pos-hero",
            "hero_lower_card": "sub-pos-lower-card",
            "split_screen": "sub-pos-split",
            "screen_focus": "sub-pos-focus",
            "brand_signature_outro": "sub-pos-outro",
        }.get(vtype, "sub-pos-hero")

        for idx_sub, sub in enumerate(sc.get("subtitles", []), start=1):
            sub_id = f"{sid}_sub{idx_sub}"
            st = round(float(sub["start"]), 3)
            sd = round(float(sub["duration"]), 3)
            raw_txt = str(sub["text"]).strip()
            sub_sections.append(
                f'<section id="{sub_id}" class="clip sub-clip" data-start="{st}" data-duration="{sd}" data-track-index="3">'
                f'  <div class="sub-wrap {sub_pos_cls}"{sub_inline_style}><div class="sub-pill">{render_inline_markup(raw_txt, "sub-accent")}</div></div>'
                f"</section>"
            )
            srt_entries.append(f"{srt_idx}\n{format_srt_ts(st)} --> {format_srt_ts(st + sd)}\n{strip_markup(raw_txt)}\n")
            srt_idx += 1

    vo_start = float(meta.get("voiceover_start_sec", 0.0))
    vo_dur = round(min(total_dur - vo_start, float(meta.get("voiceover_duration_sec", total_dur - vo_start))), 2)
    lift_safe = str(meta.get("subtitle_lift_mode", "")) == "reels_double_safe"
    root_classes = []
    if is_wc:
        root_classes.extend(["theme-warm-stone", "theme-watercolor"])
    elif is_stone:
        root_classes.append("theme-warm-stone")
    if lift_safe:
        root_classes.append("sub-lift-safe")
    root_theme_cls = f' class="{" ".join(root_classes)}"' if root_classes else ""
    wc_bg_rule = (
        f'background: #ECE6D9 url("assets/bg/{wc_bg_name}") center / cover no-repeat;'
        if wc_bg_name
        else "background: #ECE6D9;"
    )

    warm_stone_css = """
      /* ==================== WARM STONE THEME (MAU B · #E4DDD0 · ZERO-AI MINIMALIST · OUTRO 3A) ==================== */
      #root.theme-warm-stone { background: #E4DDD0; color: #1E2420; }
      .stone-canvas { position: absolute; inset: 0; background: #E4DDD0; }
      .stone-step-tag {
        position: absolute; left: 0; width: 1080px; text-align: center; z-index: 12;
        font-size: 21px; font-weight: 700; letter-spacing: 0.14em; text-transform: uppercase;
        color: #635E54;
      }
      .stone-demo-cap {
        position: absolute; z-index: 12;
        font-size: 18px; font-weight: 500; color: #635E54;
      }
      .stone-focus-meta {
        position: absolute; left: 80px; width: 920px; text-align: center; z-index: 12;
        font-size: 25px; font-weight: 500; line-height: 1.44; color: #4E4A42;
      }
      #root.theme-warm-stone .ed-title {
        left: 64px; width: 952px; font-size: 52px; font-weight: 800; line-height: 1.24;
        color: #1E2420; letter-spacing: -0.025em;
      }
      #root.theme-warm-stone .ed-title em {
        font-family: "BeVietnamPro", sans-serif;
        font-style: normal; font-weight: 800; color: #1B4D38;
        border-bottom: none; padding-bottom: 0;
      }
      #root.theme-warm-stone .hook-top-scrim {
        background: linear-gradient(180deg, rgba(24,30,27,0.72) 0%, rgba(24,30,27,0.42) 56%, rgba(24,30,27,0) 100%);
      }
      #root.theme-warm-stone .hook-line-1 { font-size: 52px; color: #FCFBF7; letter-spacing: -0.02em; }
      #root.theme-warm-stone .hook-line-2 { font-size: 52px; }
      #root.theme-warm-stone .hook-line-2 em {
        font-family: "BeVietnamPro", sans-serif;
        font-style: normal; font-weight: 800; color: #F3CA74;
        border-bottom: none; padding-bottom: 0;
      }
      #root.theme-warm-stone .chapter-title em {
        font-family: "BeVietnamPro", sans-serif;
        font-style: normal; font-weight: 800; color: #F3CA74; border-bottom: none;
      }
      #root.theme-warm-stone .stone-tight-stage {
        border-radius: 18px; overflow: hidden; background: #FFFFFF; z-index: 12;
        border: 1.5px solid #CEC6B7;
        box-shadow: 0 14px 36px rgba(30, 36, 32, 0.11);
      }
      #root.theme-warm-stone .stone-tight-stage .screen-img {
        width: 100%; height: 100%; object-fit: fill; display: block;
      }
      #root.theme-warm-stone .focus-ring {
        border-radius: 7px; border: 3.5px solid #C83E33; box-shadow: none;
      }
      #root.theme-warm-stone .stage-ripple {
        border: 3.5px solid #1B4D38; background: rgba(27, 77, 56, 0.18);
      }
      #root.theme-warm-stone .maz-prompt-card {
        background: #FCFBF7; padding: 36px 46px; gap: 15px;
        color: #1E2420; font-size: 24px; line-height: 1.48;
      }
      #root.theme-warm-stone .maz-prompt-card .p-note { color: #5B564D; font-size: 20px; font-weight: 600; }
      #root.theme-warm-stone .maz-prompt-card .b-ink { color: #1B4D38; font-weight: 800; }
      #root.theme-warm-stone .maz-prompt-card .p-list { gap: 9px; }
      #root.theme-warm-stone .maz-prompt-card .p-hl {
        margin-top: 6px; padding: 14px 18px; border-radius: 10px;
        background: #F4EFE5; border: 2px solid #C83E33; box-shadow: none;
        font-size: 23px; font-weight: 700; color: #1E2420;
      }
      .speaker-window-frame.is-balanced {
        left: 190px; top: 1098px; width: 700px; height: 822px;
        border-radius: 26px 26px 0 0; z-index: 18;
        border: 2px solid #D0C8B9; border-bottom: none;
        box-shadow: 0 12px 32px rgba(30, 36, 32, 0.13);
      }
      #root.theme-warm-stone .sub-pos-split {
        top: 948px; height: 150px; align-items: center;
      }
      #root.theme-warm-stone .sub-pos-outro { top: 1044px; }
      #root.theme-warm-stone .sub-pill {
        max-width: 960px; padding: 14px 30px; border-radius: 12px;
        background: #222B26; border: none;
        box-shadow: 0 8px 22px rgba(30, 36, 32, 0.16);
        font-size: 31px; font-weight: 600; color: #FCFBF7;
      }
      #root.theme-warm-stone .sub-accent { color: #F3CA74; font-weight: 800; }

      /* Outro 3A Minimalist Warm Stone */
      #root.theme-warm-stone .sig-logo-wrap { left: 380px; }
      #root.theme-warm-stone .sig-avatar {
        background: #FCFBF7; border: 4px solid #FCFBF7;
        box-shadow: 0 12px 30px rgba(30, 36, 32, 0.14), 0 0 0 2px #CFC7B8;
      }
      #root.theme-warm-stone .sig-pill-2a {
        background: #FCFBF7; border: 1.5px solid #CEC6B7;
        box-shadow: 0 16px 38px rgba(30, 36, 32, 0.10);
      }
      #root.theme-warm-stone .sig-name-2a { color: #1E2420; }
      #root.theme-warm-stone .sig-name-2a span { color: #1B4D38; }
      #root.theme-warm-stone .sig-line-2a { background: #DDD6C8; height: 1.5px; }
      #root.theme-warm-stone .sig-actions-2a { color: #1E2420; }
      #root.theme-warm-stone .sig-sep-2a { background: #D5CEC0; }
      #root.theme-warm-stone .sig-soc-2a {
        border: 1.5px solid #C6BEB0; background: #F5F1E9; color: #1B4D38;
      }
      #root.theme-warm-stone .sig-zalo-txt { color: #1B4D38; }
      #root.theme-warm-stone .sig-btn-2a {
        background: #F1ECE2; border: 1.5px solid #C8C0B1; color: #1E2420;
      }
      #root.theme-warm-stone .sig-btn-2a.is-saved {
        background: #1B4D38; border-color: #1B4D38; color: #FCFBF7;
        box-shadow: 0 6px 16px rgba(27, 77, 56, 0.24);
      }
      #root.theme-warm-stone .sig-ico-2a { color: #1B4D38; }
      #root.theme-warm-stone .ui-ripple {
        border: 3px solid #1B4D38; background: rgba(27, 77, 56, 0.16);
      }
    """ if is_light_tight else ""

    wc_extra_css = (
        """
      /* ==================== WATERCOLOR PAPER 2 (300GSM SAGE WASH · MALI HANDWRITING · BYVOHANG.COM SYNC) ==================== */
      @font-face { font-family: "Mali"; src: url("assets/fonts/Mali-SemiBold.ttf") format("truetype"); font-weight: 600; font-display: block; }
      @font-face { font-family: "Mali"; src: url("assets/fonts/Mali-Bold.ttf") format("truetype"); font-weight: 700; font-display: block; }

      #root.theme-watercolor { background: #ECE6D9; color: #1B2A22; }
      .wc-canvas { position: absolute; inset: 0; """ + wc_bg_rule + """ }
      #root.theme-watercolor .stone-step-tag { color: #565D54; }
      #root.theme-watercolor .stone-demo-cap {
        font-family: "Mali", cursive; font-size: 20px; font-weight: 600; color: #565D54;
      }
      #root.theme-watercolor .stone-focus-meta { color: #444D46; }
      #root.theme-watercolor .ed-title {
        font-size: 50px; line-height: 1.28; color: #1B2A22; letter-spacing: -0.02em;
      }
      #root.theme-watercolor .ed-title em {
        font-family: "Mali", cursive; font-style: normal; font-weight: 700; font-size: 54px;
        color: #1F4432; padding: 0 8px; border-radius: 4px; border-bottom: none;
        background: linear-gradient(180deg, transparent 58%, rgba(242, 206, 114, 0.56) 58%, rgba(242, 206, 114, 0.56) 92%, transparent 92%);
      }
      #root.theme-watercolor .hook-line-2 em {
        font-family: "Mali", cursive; font-style: normal; font-weight: 700; font-size: 56px;
        color: #F5CF7E; border-bottom: none;
      }
      #root.theme-watercolor .chapter-title em {
        font-family: "Mali", cursive; font-style: normal; font-weight: 700; color: #F5CF7E; border-bottom: none;
      }
      #root.theme-watercolor .stone-tight-stage {
        border-radius: 14px; border: 1.5px solid rgba(31, 58, 46, 0.16);
        box-shadow: 0 16px 38px rgba(27, 42, 34, 0.14);
      }
      #root.theme-watercolor .stone-tight-stage.is-seamless-paper {
        border: none; box-shadow: none; background: transparent; border-radius: 0;
      }
      .torn-q-card {
        position: absolute; left: 48px; width: 984px; z-index: 18; pointer-events: none;
      }
      .torn-q-card img { width: 100%; height: auto; display: block; }
      #root.sub-lift-safe .sub-pos-hero { top: 1370px; }
      #root.sub-lift-safe .sub-pos-hero-compact { top: 1370px; }
      #root.sub-lift-safe .sub-pos-focus { top: 1320px; }
      #root.theme-watercolor .focus-ring {
        border-radius: 8px; border: 3.5px solid #A84F2F; box-shadow: none;
      }
      #root.theme-watercolor .stage-ripple {
        border: 3.5px solid #A84F2F; background: rgba(168, 79, 47, 0.20);
      }
      #root.theme-watercolor .maz-prompt-card {
        background: #FCFBF7; color: #1B2A22;
      }
      #root.theme-watercolor .maz-prompt-card .p-note {
        font-family: "Mali", cursive; color: #565D54; font-size: 21px;
      }
      #root.theme-watercolor .maz-prompt-card .b-ink { color: #1F3A2E; }
      #root.theme-watercolor .maz-prompt-card .p-hl {
        background: #F4EFE5; border: 2px solid #A84F2F; color: #1B2A22;
      }
      #root.theme-watercolor .speaker-window-frame.is-balanced {
        border: 2px solid rgba(31, 58, 46, 0.16); border-bottom: none;
        box-shadow: 0 14px 36px rgba(27, 42, 34, 0.15);
      }
      #root.theme-watercolor .sub-pill {
        background: #1F3A2E; color: #FAF8F4;
        box-shadow: 0 10px 26px rgba(27, 42, 34, 0.18);
      }
      #root.theme-watercolor .sub-accent { color: #F5CF7E; }
      #root.theme-watercolor .sub-pos-outro { top: 1120px; }

      /* Vertical 9:16 Watercolor Signature Outro */
      .wc-outro-frame {
        position: absolute; inset: 62px; border-radius: 24px;
        border: 1.5px solid rgba(31, 58, 46, 0.22); pointer-events: none; z-index: 6;
      }
      .wc-vo-stack {
        position: absolute; left: 90px; top: 430px; width: 900px; z-index: 10;
        display: flex; flex-direction: column; align-items: center; text-align: center;
      }
      .wc-vo-logo {
        width: 274px; height: 274px; border-radius: 50%; overflow: hidden;
        background: #FFFFFF; box-shadow: 0 18px 42px rgba(27, 42, 34, 0.17);
      }
      .wc-vo-logo img { width: 100%; height: 100%; object-fit: cover; display: block; }
      .wc-vo-name {
        margin-top: 32px; font-family: "Mali", cursive; font-size: 56px; font-weight: 700;
        color: #1B2A22; line-height: 1.16;
      }
      .wc-vo-subname {
        margin-top: 8px; font-family: "BeVietnamPro", sans-serif; font-size: 24px; font-weight: 700;
        letter-spacing: 0.18em; color: #1F4432; text-transform: uppercase;
      }
      .wc-vo-rule {
        margin-top: 24px; width: 110px; height: 1.5px; background: rgba(31, 58, 46, 0.28);
      }
      .wc-vo-actions {
        margin-top: 30px; display: flex; align-items: center; justify-content: center; gap: 16px;
      }
      .wc-btn-wrap { position: relative; width: 190px; height: 52px; }
      .wc-btn {
        position: absolute; inset: 0; border-radius: 999px;
        background: rgba(255, 255, 255, 0.90); border: 1.5px solid rgba(31, 58, 46, 0.28);
        color: #1F3A2E; font-size: 18px; font-weight: 800; letter-spacing: 0.06em;
        display: flex; align-items: center; justify-content: center;
      }
      .wc-btn.is-saved {
        background: #A84F2F; border-color: #A84F2F; color: #FAF8F4;
        box-shadow: 0 10px 24px rgba(168, 79, 47, 0.24);
      }
      .wc-vo-bell { width: 32px; height: 32px; color: #1F3A2E; flex-shrink: 0; }
      .wc-vo-ico {
        width: 46px; height: 46px; border-radius: 50%;
        border: 1.5px solid rgba(31, 58, 46, 0.25); background: rgba(255, 255, 255, 0.88);
        display: inline-flex; align-items: center; justify-content: center; color: #1F3A2E;
      }
      .wc-zalo-txt { font-size: 13px; font-weight: 800; letter-spacing: -0.02em; color: #1F3A2E; }
      .wc-vo-domain {
        margin-top: 30px; font-family: "Mali", cursive; font-size: 26px; font-weight: 600; color: #4A544C;
      }
      #root.theme-watercolor .ui-ripple {
        border: 3px solid #A84F2F; background: rgba(168, 79, 47, 0.20);
      }
    """
        if is_wc
        else ""
    )

    html_doc = f"""<!doctype html>
<html lang="vi">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>{esc(meta.get("title", "Võ Hằng · Mẹ Xanh Lá"))}</title>
    <script src="assets/js/gsap.min.js"></script>
    <style>
      @font-face {{ font-family: "BeVietnamPro"; src: url("assets/fonts/BeVietnamPro-Regular.ttf") format("truetype"); font-weight: 400; font-display: block; }}
      @font-face {{ font-family: "BeVietnamPro"; src: url("assets/fonts/BeVietnamPro-Medium.ttf") format("truetype"); font-weight: 500; font-display: block; }}
      @font-face {{ font-family: "BeVietnamPro"; src: url("assets/fonts/BeVietnamPro-SemiBold.ttf") format("truetype"); font-weight: 600; font-display: block; }}
      @font-face {{ font-family: "BeVietnamPro"; src: url("assets/fonts/BeVietnamPro-Bold.ttf") format("truetype"); font-weight: 700; font-display: block; }}
      @font-face {{ font-family: "BeVietnamPro"; src: url("assets/fonts/BeVietnamPro-ExtraBold.ttf") format("truetype"); font-weight: 800; font-display: block; }}

      :root {{
        --forest-deep: #0D261C;
        --forest-mid: #133326;
        --card: #FFFDF7;
        --gold: #D98A1A;
        --gold-soft: #F7C97E;
        --accent-red: #D6453A;
      }}
      * {{ box-sizing: border-box; margin: 0; padding: 0; }}
      html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: var(--forest-deep); color: var(--card); font-family: "BeVietnamPro", sans-serif; }}
      #root {{ position: relative; width: 1080px; height: 1920px; background: var(--forest-deep); overflow: hidden; }}

      /* Continuous Matted Speaker Video Layer */
      .speaker-shell {{
        position: absolute; left: 0; top: 0; width: 1080px; height: 1920px;
        overflow: hidden; z-index: 4; pointer-events: none;
      }}
      .speaker-vid {{ width: 100%; height: 100%; object-fit: cover; display: block; }}

      .clip {{ position: absolute; inset: 0; width: 1080px; height: 1920px; pointer-events: none; z-index: 8; }}
      .outro-scene {{ z-index: 20; }}

      /* Deep Forest Green Dai Lam Moc Canvas */
      .forest-canvas {{
        position: absolute; inset: 0;
        background:
          radial-gradient(circle at 50% 24%, rgba(36, 94, 68, 0.42) 0%, rgba(14, 41, 30, 0) 62%),
          linear-gradient(180deg, #0D261C 0%, #133326 52%, #0B1F17 100%);
      }}
      .forest-grid {{
        position: absolute; inset: 0;
        background-image:
          linear-gradient(rgba(255,253,247,0.028) 1px, transparent 1px),
          linear-gradient(90deg, rgba(255,253,247,0.028) 1px, transparent 1px);
        background-size: 48px 48px;
      }}

      /* Optional Opening Hook Headline Overlay on Hero Full (top safe zone y=225..445 above head) */
      .hook-scene {{ z-index: 16; }}
      .hook-top-scrim {{
        position: absolute; left: 0; top: 0; width: 1080px; height: 520px;
        background: linear-gradient(180deg, rgba(13,38,28,0.82) 0%, rgba(13,38,28,0.54) 55%, rgba(13,38,28,0) 100%);
      }}
      .hook-title-box {{
        position: absolute; left: 60px; top: 236px; width: 960px;
        text-align: center;
      }}
      .hook-line-1 {{
        font-size: 54px; font-weight: 800; line-height: 1.22; color: var(--card);
        letter-spacing: -0.02em; text-shadow: 0 6px 22px rgba(0,0,0,0.45);
      }}
      .hook-line-2 {{
        margin-top: 4px; font-size: 56px; line-height: 1.22;
        text-shadow: 0 6px 22px rgba(0,0,0,0.45);
      }}
      .hook-line-2 em {{
        font-family: Georgia, "Times New Roman", serif;
        font-style: italic; font-weight: 700; color: var(--gold-soft);
        border-bottom: 4px solid var(--gold); padding-bottom: 3px;
      }}

      /* Act 1 Lower Real Google Sheet Card */
      .lower-real-card {{
        position: absolute; left: 80px; top: 910px; width: 920px; height: 440px;
        border-radius: 24px; overflow: hidden; background: #FFFFFF;
        border: 3px solid rgba(255,253,247,0.95);
        box-shadow: 0 24px 54px rgba(19,34,28,0.32);
      }}
      .lower-real-card img {{ width: 100%; height: 100%; object-fit: cover; object-position: left top; display: block; }}

      /* Split-Screen Editorial Header (Sans + Italic Serif Gold) */
      .ed-step-pill {{
        position: absolute; top: 100px; left: 0; width: 1080px;
        display: flex; justify-content: center; z-index: 12;
      }}
      .ed-step-pill span {{
        display: inline-flex; align-items: center; gap: 10px;
        padding: 7px 20px; border-radius: 999px;
        background: rgba(255,253,247,0.08);
        border: 1px solid rgba(255,253,247,0.18);
        font-size: 20px; font-weight: 600; color: #EDE6D6;
      }}
      .ed-dot {{ width: 8px; height: 8px; border-radius: 50%; background: var(--gold-soft); }}
      .ed-title {{
        position: absolute; left: 70px; width: 940px; z-index: 12;
        text-align: center; font-size: 56px; font-weight: 800; line-height: 1.24;
        color: var(--card); letter-spacing: -0.02em;
      }}
      .ed-title em {{
        font-family: Georgia, "Times New Roman", serif;
        font-style: italic; font-weight: 700; color: var(--gold-soft);
        border-bottom: 3.5px solid var(--gold); padding-bottom: 2px;
      }}

      /* Huge 920x860 Real Tutorial Stage (Maz Tall Proportions!) */
      .real-frame {{
        position: absolute; left: 80px; top: 332px; width: 920px; height: 860px;
        border-radius: 26px; overflow: hidden; background: #FFFFFF; z-index: 12;
        border: 1.5px solid rgba(255,253,247,0.22);
        box-shadow: 0 28px 68px rgba(0,0,0,0.46), 0 0 0 1px rgba(255,253,247,0.08);
      }}
      .real-frame.contain-mode {{ background: #F5F5F3; }}
      /* L4 Speaker-Hidden Full Focus Stage (960x960 centered in Reels dual safe zone) */
      .ed-step-pill.is-focus {{ top: 120px; }}
      .focus-stage {{
        position: absolute; left: 60px; top: 372px; width: 960px; height: 960px;
        border-radius: 28px; overflow: hidden; background: #FFFFFF; z-index: 12;
        border: 2px solid rgba(247,201,126,0.30);
        box-shadow: 0 30px 76px rgba(0,0,0,0.52), 0 0 0 1px rgba(255,253,247,0.10);
      }}
      .focus-stage.contain-mode {{ background: #F5F5F3; }}
      /* L2 Maz Chapter Reveal (above head + compact preview card below neck) */
      .chapter-scene {{ z-index: 16; }}
      .chapter-header-box {{
        position: absolute; left: 60px; top: 226px; width: 960px;
        display: flex; flex-direction: column; align-items: center; gap: 10px; text-align: center;
      }}
      .chapter-num-pill {{
        display: inline-block; padding: 6px 22px; border-radius: 999px;
        background: rgba(217,138,26,0.92); color: #FFFDF7;
        font-size: 22px; font-weight: 800; letter-spacing: 0.06em;
        box-shadow: 0 6px 18px rgba(0,0,0,0.28);
      }}
      .chapter-title {{
        font-size: 54px; font-weight: 800; line-height: 1.22; color: var(--card);
        text-shadow: 0 6px 22px rgba(0,0,0,0.48);
      }}
      .chapter-title em {{
        font-family: Georgia, "Times New Roman", serif;
        font-style: italic; font-weight: 700; color: var(--gold-soft);
        border-bottom: 3.5px solid var(--gold); padding-bottom: 2px;
      }}
      .chapter-preview-card {{
        position: absolute; left: 190px; top: 1500px; width: 700px; height: 310px;
        border-radius: 22px; overflow: hidden; background: #FFFFFF;
        border: 2.5px solid rgba(247,201,126,0.80);
        box-shadow: 0 22px 48px rgba(0,0,0,0.42);
      }}
      .chapter-preview-card img {{ width: 100%; height: 100%; object-fit: cover; object-position: center top; display: block; }}
      /* E4 Guided Stage Cursor + Ripple */
      .stage-cursor {{
        position: absolute; left: 0; top: 0; width: 46px; height: 46px;
        z-index: 30; pointer-events: none;
        filter: drop-shadow(0 5px 10px rgba(0,0,0,0.45));
      }}
      .stage-ripple {{
        position: absolute; width: 68px; height: 68px; margin-left: -34px; margin-top: -34px;
        border-radius: 50%; border: 4px solid var(--gold); background: rgba(217,138,26,0.24);
        z-index: 28; opacity: 0; pointer-events: none;
      }}
      .stage-cam {{ position: relative; width: 100%; height: 100%; display: flex; align-items: center; justify-content: center; }}
      .screen-img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
      .screen-img.is-contain {{ object-fit: contain; }}

      .demo-tag {{
        position: absolute; right: 16px; top: 16px; z-index: 25;
        padding: 6px 14px; border-radius: 999px;
        background: rgba(13, 38, 28, 0.88);
        border: 1px solid rgba(247, 201, 126, 0.55);
        color: #F7C97E; font-size: 16px; font-weight: 700; letter-spacing: 0.04em;
        box-shadow: 0 4px 12px rgba(0,0,0,0.22);
      }}
      .focus-ring {{
        position: absolute; border-radius: 10px;
        border: 3px solid var(--accent-red);
        box-shadow: 0 0 0 4px rgba(214,69,58,0.14);
        pointer-events: none; z-index: 20;
      }}

      /* Maz Plain Paper Prompt Card */
      .maz-prompt-card {{
        width: 100%; height: 100%; background: #F3F2EE;
        padding: 50px 56px; display: flex; flex-direction: column; justify-content: center; gap: 22px;
        color: #1A1F1C; font-size: 27px; line-height: 1.54; font-weight: 500;
      }}
      .maz-prompt-card .p-note {{ color: #1A4D38; font-weight: 700; font-size: 23px; }}
      .maz-prompt-card .b-ink {{ font-weight: 800; color: #111D17; }}
      .maz-prompt-card .p-list {{ padding-left: 8px; display: flex; flex-direction: column; gap: 11px; }}
      .maz-prompt-card .p-hl {{
        margin-top: 8px; padding: 16px 20px; border-radius: 12px;
        background: #FFFFFF; border: 2.5px solid var(--accent-red);
        box-shadow: 0 0 0 4px rgba(214,69,58,0.10);
        font-weight: 700; color: #16231D;
      }}

      /* Live Web App HTML + Real Google Sheet Pair */
      .live-app-stage {{
        width: 100%; height: 100%; background: #EFECE5;
        display: flex; align-items: center; justify-content: center; gap: 24px; padding: 30px;
      }}
      .phone-real {{
        width: 400px; height: 760px; border-radius: 34px; background: #1B2420; padding: 11px;
        box-shadow: 0 18px 36px rgba(19,34,28,0.20); flex-shrink: 0;
      }}
      .phone-inner {{
        width: 100%; height: 100%; border-radius: 25px; overflow: hidden;
        background: #FAF5E8; padding: 20px; font-family: "Segoe UI", sans-serif; color: #13221C;
      }}
      .wa-sum {{ background: #1A4D38; color: #FFFDF7; border-radius: 16px; padding: 18px 20px; margin-bottom: 16px; }}
      .wa-sum-lbl {{ font-size: 13px; opacity: 0.85; letter-spacing: 0.4px; }}
      .wa-sum-val {{ font-size: 30px; font-weight: 800; color: #F7C97E; margin-top: 4px; }}
      .wa-card {{ background: #FFFDF7; border-radius: 16px; padding: 18px; margin-bottom: 16px; box-shadow: 0 4px 12px rgba(19,34,28,0.06); }}
      .wa-card h4 {{ font-size: 16px; color: #1E563F; margin-bottom: 12px; }}
      .wa-lbl {{ font-size: 13px; font-weight: 600; color: #4A5D52; margin-bottom: 5px; }}
      .wa-inp {{ width: 100%; padding: 11px 13px; border: 1.5px solid #E4DEC9; border-radius: 10px; font-size: 15px; background: #FFF; color: #13221C; margin-bottom: 10px; }}
      .wa-btn {{ width: 100%; padding: 13px; border-radius: 11px; background: #D98A1A; color: #FFF; font-size: 15px; font-weight: 700; text-align: center; }}
      .wa-row {{ display: flex; justify-content: space-between; align-items: center; padding: 9px 0; border-bottom: 1px solid #F0EAD8; font-size: 14px; }}
      .wa-row:last-child {{ border-bottom: 0; }}
      .wa-amt {{ font-weight: 700; color: #1A4D38; }}
      .sheet-real-side {{
        flex: 1; height: 760px; border-radius: 18px; overflow: hidden; background: #FFF;
        border: 1px solid rgba(26,77,56,0.15); box-shadow: 0 10px 24px rgba(19,34,28,0.08);
        display: flex; flex-direction: column;
      }}
      .sheet-real-side img {{ width: 100%; flex: 1; object-fit: cover; object-position: left top; }}
      .sheet-sync-bar {{
        padding: 14px 18px; background: #FFFFFF; border-top: 1px solid #E6E8E6;
        font-size: 16px; font-weight: 700; color: #1A4D38; display: flex; justify-content: space-between;
      }}

      /* Compact 29% Speaker Window Background + Crisp Frame Border */
      .speaker-window-bg {{
        position: absolute; left: 100px; top: 1356px; width: 880px; height: 564px;
        border-radius: 32px 32px 0 0; overflow: hidden; z-index: 10; background: #D8D4C8;
      }}
      .speaker-window-bg .sb-bg {{
        position: absolute; inset: -16px; width: calc(100% + 32px); height: calc(100% + 32px);
        object-fit: cover; object-position: 50% 25%;
        filter: blur(12px) brightness(0.98);
      }}
      .speaker-window-frame {{
        position: absolute; left: 100px; top: 1356px; width: 880px; height: 564px;
        border-radius: 32px 32px 0 0; z-index: 18; pointer-events: none;
        border: 2px solid rgba(255,253,247,0.22); border-bottom: none;
        box-shadow: 0 -10px 44px rgba(0,0,0,0.38);
      }}
      .speaker-window-frame.is-compact {{
        left: 300px; width: 480px; border-radius: 28px 28px 0 0;
        border: 2px solid rgba(247,201,126,0.38); border-bottom: none;
      }}

      /* Compact Auto-Width Subtitle Pills */
      .sub-clip {{ z-index: 50; }}
      .sub-wrap {{
        position: absolute; left: 60px; width: 960px;
        display: flex; justify-content: center;
      }}
      .sub-pos-hero {{ top: 1340px; }}
      .sub-pos-hero-compact {{ top: 1410px; }}
      .sub-pos-lower-card {{ top: 1368px; }}
      .sub-pos-split {{ top: 1232px; }}
      .sub-pos-focus {{ top: 1380px; }}
      .sub-pos-outro {{ top: 1220px; }}
      .sub-pill {{
        display: inline-block; max-width: 900px;
        padding: 14px 32px; border-radius: 14px;
        background: rgba(9, 24, 18, 0.90);
        border: 1px solid rgba(255,253,247,0.16);
        box-shadow: 0 12px 30px rgba(0,0,0,0.34);
        font-size: 31px; font-weight: 600; line-height: 1.32;
        color: var(--card); text-align: center;
      }}
      .sub-accent {{ color: #F9D17A; font-weight: 800; }}

      /* Outro MẪU 2A (Locked Deep Forest + Deep Emerald Glass Card + Gold Accent) */
      .ui-cursor {{
        position: absolute; left: 0; top: 0; width: 42px; height: 42px;
        z-index: 36; pointer-events: none;
        filter: drop-shadow(0 5px 10px rgba(0,0,0,0.42));
      }}
      .ui-ripple {{
        position: absolute; width: 64px; height: 64px; margin-left: -32px; margin-top: -32px;
        border-radius: 50%; border: 3.5px solid var(--gold-soft); background: rgba(247,201,126,0.20);
        z-index: 34; opacity: 0; pointer-events: none;
      }}
      .sig-stage {{ position: absolute; inset: 0; width: 1080px; height: 1920px; pointer-events: none; }}
      .sig-wm-bg {{
        position: absolute; top: 680px; left: -80px; right: -80px;
        display: flex; flex-direction: column; align-items: center; gap: 12px; opacity: 0;
      }}
      .sig-wm-row {{
        font-size: 76px; font-weight: 800; letter-spacing: 0.08em; white-space: nowrap;
        color: transparent; -webkit-text-stroke: 1.5px rgba(255,253,247,0.06); line-height: 1.06;
      }}
      .sig-wm-row.is-mid {{ color: rgba(255,253,247,0.075); -webkit-text-stroke: 0px; }}
      .sig-logo-wrap {{
        position: absolute; left: 340px; top: 670px; width: 320px; height: 320px;
        display: flex; align-items: center; justify-content: center; z-index: 12;
      }}
      .sig-ring-svg {{ position: absolute; inset: 0; width: 320px; height: 320px; }}
      .sig-avatar {{
        width: 280px; height: 280px; border-radius: 50%; overflow: hidden;
        background: var(--card); border: 5px solid var(--card);
        box-shadow: 0 18px 42px rgba(0,0,0,0.42);
      }}
      .sig-avatar img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
      .sig-pill-2a {{
        position: absolute; left: 210px; top: 744px; width: 736px; height: 176px;
        border-radius: 26px;
        background: linear-gradient(135deg, #174633 0%, #0F3123 100%);
        border: 2px solid rgba(247,201,126,0.55);
        box-shadow: 0 26px 60px rgba(0,0,0,0.48), inset 0 1px 0 rgba(255,253,247,0.16);
        display: flex; align-items: center; z-index: 8;
      }}
      .sig-pill-inner {{
        width: 100%; padding: 18px 34px 18px 150px;
        display: flex; flex-direction: column; justify-content: center; gap: 14px;
      }}
      .sig-name-2a {{
        font-size: 33px; font-weight: 800; color: var(--card);
        letter-spacing: 0.04em; white-space: nowrap; line-height: 1.15;
      }}
      .sig-name-2a span {{ color: var(--gold-soft); }}
      .sig-line-2a {{
        width: 100%; height: 2px;
        background: linear-gradient(90deg, #D98A1A 0%, rgba(247,201,126,0.22) 100%);
        border-radius: 2px;
      }}
      .sig-actions-2a {{ display: flex; align-items: center; gap: 20px; color: var(--card); }}
      .sig-sep-2a {{ width: 1.5px; height: 26px; background: rgba(255,253,247,0.26); border-radius: 2px; }}
      .sig-socials {{ display: flex; align-items: center; gap: 14px; }}
      .sig-soc-2a {{
        width: 36px; height: 36px; border-radius: 10px;
        border: 1.8px solid rgba(247,201,126,0.65);
        display: inline-flex; align-items: center; justify-content: center;
        color: var(--card);
      }}
      .sig-zalo-txt {{ font-size: 12px; font-weight: 800; letter-spacing: -0.02em; line-height: 1; color: var(--card); }}
      .sig-btn-wrap {{ position: relative; width: 176px; height: 42px; }}
      .sig-btn-2a {{
        position: absolute; inset: 0; border-radius: 999px;
        background: rgba(255,253,247,0.14); border: 1.5px solid rgba(247,201,126,0.55);
        color: var(--card); font-size: 16px; font-weight: 800; letter-spacing: 0.05em;
        display: flex; align-items: center; justify-content: center;
      }}
      .sig-btn-2a.is-saved {{
        background: linear-gradient(135deg, #E59824 0%, #C97A12 100%);
        border-color: #F7C97E; color: var(--card);
        box-shadow: 0 6px 18px rgba(217,138,26,0.38);
      }}
      .sig-ico-2a {{ width: 26px; height: 26px; color: var(--gold-soft); flex-shrink: 0; }}
{warm_stone_css}
{wc_extra_css}
    </style>
  </head>
  <body>
    <div id="root"{root_theme_cls} data-composition-id="main" data-start="0" data-width="1080" data-height="1920" data-duration="{total_dur}">
      <div id="speaker-shell" class="speaker-shell">
        <video id="vid-speaker" class="speaker-vid" src="assets/video/{esc(vid_name)}" data-start="0" data-duration="{vid_dur:.2f}" data-track-index="0" muted playsinline preload="auto"></video>
      </div>
      {"".join(scene_sections)}
      {"".join(sub_sections)}

      <audio id="aud-voice" src="assets/audio/{esc(vo_name)}" data-start="{vo_start:.2f}" data-duration="{vo_dur:.2f}" data-track-index="2" data-volume="1.0"></audio>
      {"".join(sfx_tags)}
    </div>

    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      {" ".join(gsap_blocks)}
      window.__timelines["main"] = tl;
      tl.seek(0, false);
    </script>
  </body>
</html>
"""
    idx_file = hf_dir / "index.html"
    idx_file.unlink(missing_ok=True)
    idx_file.write_text(html_doc, encoding="utf-8")

    hf_json = hf_dir / "hyperframes.json"
    hf_json.unlink(missing_ok=True)
    hf_json.write_text(
        json.dumps(
            {"name": sb_path.parent.name, "entry": "index.html", "fps": 30, "width": 1080, "height": 1920, "duration": total_dur},
            indent=2,
        ),
        encoding="utf-8",
    )

    srt_file = hf_dir / "phu-de.srt"
    srt_file.unlink(missing_ok=True)
    srt_file.write_text("\n".join(srt_entries), encoding="utf-8")
    tag_mode = "WATERCOLOR2+BYVOHANG" if is_wc else ("WARM_STONE+3A" if is_stone else "FOREST+2A")
    print(f"[COMPILED HYBRID MAZ v4 {tag_mode}] {idx_file} (duration={total_dur}s, scenes={len(sb['scenes'])}, 0% BGM)")
    return hf_dir


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--storyboard", required=True)
    args = ap.parse_args()
    compile_project(Path(args.storyboard).resolve())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
