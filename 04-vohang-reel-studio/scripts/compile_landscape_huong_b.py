#!/usr/bin/env python3
"""Compile a 16:9 (1920x1080 @ 30fps) Big-Screen Tutorial HyperFrames composition
in Võ Hằng · Mẹ Xanh Lá 'Nắng Sớm Xuyên Tán Lá (Hướng B)' brand style:
- Giant 1720x864 tutorial viewport (zero stacked step lists underneath; subtitles sit cleanly below at y=990..1062 without covering 1 pixel of the tutorial screen).
- Only the currently spoken step label appears at top-right, and only the active spoken sentence appears in the subtitle bar.
- Single circular Logo 1 at top-left (periodically sliding out 'Võ Hằng · Mẹ Xanh Lá' and retracting; 0 slogan).
- Closing animated signature scene (brand_signature_outro: spinning Logo 1 -> horizontal dark-forest pill 'VÕ HẰNG · MẸ XANH LÁ' + Save & Bell click, 0 slogan).
"""
import argparse
import html
import json
import math
import shutil
import wave
from pathlib import Path

STUDIO_DIR = Path(__file__).resolve().parent.parent
RESOURCES_DIR = STUDIO_DIR / "resources"


def esc(s: object) -> str:
    return html.escape(str(s or ""), quote=True)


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


def highlight_kw_html(text: str, kw: str) -> str:
    safe_txt = esc(text)
    safe_kw = esc(kw.strip()) if kw else ""
    if safe_kw and safe_kw in safe_txt:
        return safe_txt.replace(safe_kw, f'<span class="kw">{safe_kw}</span>', 1)
    return safe_txt


def synthesize_soft_sfx(sfx_dir: Path) -> None:
    """Ensure crisp, subtle 48kHz WAV UI click & soft transition chime exist offline."""
    import numpy as np

    sfx_dir.mkdir(parents=True, exist_ok=True)
    sr = 48000

    click_p = sfx_dir / "ui_click.wav"
    if not click_p.exists():
        n = int(0.08 * sr)
        t = np.arange(n) / sr
        sig = (np.sin(2 * np.pi * 1350 * t) * np.exp(-t * 95) + 0.5 * np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 150)) * 0.32
        pcm = np.clip(np.stack([sig, sig], axis=1) * 32767, -32767, 32767).astype(np.int16)
        with wave.open(str(click_p), "wb") as wf:
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(pcm.tobytes())

    chime_p = sfx_dir / "soft_chime.wav"
    if not chime_p.exists():
        n = int(0.45 * sr)
        t = np.arange(n) / sr
        sig = (np.sin(2 * np.pi * 880 * t) * np.exp(-t * 9) + 0.45 * np.sin(2 * np.pi * 1318.5 * t) * np.exp(-t * 12)) * 0.22
        pcm = np.clip(np.stack([sig, sig], axis=1) * 32767, -32767, 32767).astype(np.int16)
        with wave.open(str(chime_p), "wb") as wf:
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(pcm.tobytes())


def synthesize_warm_bgm(total_sec: float, out_wav: Path) -> None:
    import numpy as np

    if out_wav.exists() and out_wav.stat().st_size > 100000:
        return
    sr = 48000
    n_samples = int(math.ceil((total_sec + 1.5) * sr))
    chords = [
        [261.63, 329.63, 392.00, 493.88],  # Cmaj7
        [220.00, 261.63, 329.63, 392.00],  # Am7
        [174.61, 220.00, 261.63, 349.23],  # Fmaj7
        [196.00, 246.94, 293.66, 392.00],  # G6
    ]
    bar_len = 4.0
    left = np.zeros(n_samples, dtype=np.float64)
    right = np.zeros(n_samples, dtype=np.float64)
    n_bars = int(math.ceil((total_sec + 1.5) / bar_len))
    for bar in range(n_bars):
        chord = chords[bar % len(chords)]
        s_i = int(bar * bar_len * sr)
        e_i = min(n_samples, int((bar + 1) * bar_len * sr))
        seg_n = e_i - s_i
        if seg_n <= 0:
            continue
        ts = np.arange(seg_n, dtype=np.float64) / sr
        env = np.sin(math.pi * np.clip(ts / bar_len, 0.0, 1.0)) ** 0.8
        for idx, freq in enumerate(chord):
            w_l = np.sin(2 * math.pi * (freq + 0.2) * ts)
            w_r = np.sin(2 * math.pi * (freq - 0.2) * ts)
            g = 0.045 / (1.0 + 0.2 * idx)
            left[s_i:e_i] += w_l * g * env
            right[s_i:e_i] += w_r * g * env
    fade = min(int(2.0 * sr), n_samples // 5)
    left[:fade] *= np.linspace(0.0, 1.0, fade)
    right[:fade] *= np.linspace(0.0, 1.0, fade)
    left[-fade:] *= np.linspace(1.0, 0.0, fade)
    right[-fade:] *= np.linspace(1.0, 0.0, fade)
    pcm = np.clip(np.stack([left, right], axis=1) * 32767.0, -32767, 32767).astype(np.int16)
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


CURSOR_SVG = (
    '<svg viewBox="0 0 36 36" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<path d="M7 4L29 16.5L18.2 19.8L13.5 30.5L7 4Z" fill="#13221C" stroke="#FCFBF7" stroke-width="2.6" stroke-linejoin="round"/>'
    "</svg>"
)


def compile_project(sb_path: Path) -> Path:
    sb = json.loads(sb_path.read_text(encoding="utf-8"))
    project_dir = sb_path.parent
    hf_dir = project_dir / "hf_build"
    assets_dir = hf_dir / "assets"
    for sub in ("fonts", "js", "brand", "screens", "audio", "sfx"):
        (assets_dir / sub).mkdir(parents=True, exist_ok=True)

    # Copy offline fonts, GSAP, and Logo 1
    for f_font in (RESOURCES_DIR / "fonts").glob("*.ttf"):
        copy_if_needed(f_font, assets_dir / "fonts" / f_font.name)
    copy_if_needed(RESOURCES_DIR / "js" / "gsap.min.js", assets_dir / "js" / "gsap.min.js")
    logo_src = RESOURCES_DIR / "brand" / "vohang-logo-circle.png"
    if not logo_src.exists():
        logo_src = RESOURCES_DIR / "brand" / "emblem.png"
    copy_if_needed(logo_src, assets_dir / "brand" / "vohang-logo-circle.png")

    meta = sb["meta"]
    total_dur = round(float(meta["duration_sec"]), 2)
    brand_name = meta.get("brand_name", "Võ Hằng · Mẹ Xanh Lá")

    # Copy master voiceover & generate gentle warm BGM + SFX
    vo_rel = meta["voiceover_file"]
    vo_src = (project_dir / vo_rel).resolve()
    copy_if_needed(vo_src, assets_dir / "audio" / vo_src.name)
    bgm_dst = assets_dir / "audio" / "bgm_warm.wav"
    synthesize_warm_bgm(total_dur, bgm_dst)
    synthesize_soft_sfx(assets_dir / "sfx")

    # Copy referenced screens
    for sc in sb["scenes"]:
        for k in ("screen_file", "after_screen_file"):
            rel = sc.get(k)
            if rel:
                s_p = (project_dir / rel).resolve()
                copy_if_needed(s_p, assets_dir / "screens" / s_p.name)

    scene_sections: list[str] = []
    sub_sections: list[str] = []
    sfx_tags: list[str] = []
    gsap_blocks: list[str] = []
    srt_entries: list[str] = []
    srt_idx = 1

    # Periodic subtle brand slide-out at top-left (only during tutorial scenes, hidden on signature outro)
    outro_start = total_dur
    for sc in sb["scenes"]:
        if sc.get("visual_type") == "brand_signature_outro":
            outro_start = min(outro_start, float(sc["start"]))

    gsap_blocks.append("gsap.set('#vh-top-pill', { autoAlpha: 0, scaleX: 0.75 });")
    gsap_blocks.append("gsap.set('#vh-top-name', { autoAlpha: 0, x: -8 });")
    for t_pop in (14.0, 48.0):
        if t_pop + 5.2 < outro_start - 1.0:
            gsap_blocks.append(
                f"tl.to('#vh-top-pill', {{ autoAlpha: 1, scaleX: 1, duration: 0.36, ease: 'power3.out' }}, {t_pop:.2f});"
                f"tl.to('#vh-top-name', {{ autoAlpha: 1, x: 0, duration: 0.28, ease: 'power2.out' }}, {t_pop + 0.14:.2f});"
                f"tl.to('#vh-top-name', {{ autoAlpha: 0, x: -6, duration: 0.22, ease: 'power2.in' }}, {t_pop + 4.40:.2f});"
                f"tl.to('#vh-top-pill', {{ autoAlpha: 0, scaleX: 0.75, duration: 0.30, ease: 'power2.in' }}, {t_pop + 4.50:.2f});"
            )
    if outro_start < total_dur:
        gsap_blocks.append(f"tl.to('#vh-top-brand', {{ autoAlpha: 0, duration: 0.25 }}, {max(0.0, outro_start - 0.1):.2f});")

    for idx_s, sc in enumerate(sb["scenes"], start=1):
        sid = f"sc{idx_s}"
        s_start = round(float(sc["start"]), 3)
        s_dur = round(float(sc["duration"]), 3)
        vtype = sc.get("visual_type", "screen_tutorial")

        if vtype == "brand_signature_outro":
            sig_title = esc(sc.get("signature_name", brand_name.upper()))
            sig_save = esc(sc.get("save_label", "LƯU VIDEO"))
            sig_saved = esc(sc.get("saved_label", "ĐÃ LƯU"))
            scene_sections.append(
                f'<section id="{sid}" class="clip" data-start="{s_start}" data-duration="{s_dur}" data-track-index="1">'
                f'  <div class="sig-stage">'
                f'    <div id="{sid}-wm" class="sig-wm-bg">'
                f'      <div class="sig-wm-row">{sig_title} &middot; {sig_title}</div>'
                f'      <div class="sig-wm-row">{sig_title} &middot; {sig_title}</div>'
                f'      <div class="sig-wm-row is-mid">{sig_title} &middot; {sig_title}</div>'
                f'      <div class="sig-wm-row">{sig_title} &middot; {sig_title}</div>'
                f'      <div class="sig-wm-row">{sig_title} &middot; {sig_title}</div>'
                f"    </div>"
                f'    <div id="{sid}-pill" class="sig-pill">'
                f'      <div class="sig-pill-inner">'
                f'        <div id="{sid}-name" class="sig-name">{sig_title}</div>'
                f'        <div id="{sid}-line" class="sig-line"></div>'
                f'        <div id="{sid}-acts" class="sig-actions">'
                f'          <svg class="sig-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 9V5a3 3 0 0 0-3-3l-4 9v11h11.28a2 2 0 0 0 2-1.7l1.38-9a2 2 0 0 0-2-2.3zM7 22H4a2 2 0 0 1-2-2v-7a2 2 0 0 1 2-2h3"/></svg>'
                f'          <div class="sig-btn-wrap">'
                f'            <div id="{sid}-btn-idle" class="sig-btn">{sig_save}</div>'
                f'            <div id="{sid}-btn-done" class="sig-btn is-saved">{sig_saved}</div>'
                f"          </div>"
                f'          <svg id="{sid}-bell" class="sig-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.73 21a2 2 0 0 1-3.46 0"/></svg>'
                f"        </div>"
                f"      </div>"
                f"    </div>"
                f'    <div id="{sid}-logo" class="sig-logo-wrap">'
                f'      <svg class="sig-ring-svg" viewBox="0 0 360 360">'
                f'        <circle cx="180" cy="180" r="170" fill="none" stroke="#1B4332" stroke-width="5" stroke-dasharray="90 22 40 22"/>'
                f'        <circle cx="180" cy="180" r="160" fill="none" stroke="#CA8A04" stroke-width="3" stroke-dasharray="55 30"/>'
                f"      </svg>"
                f'      <div class="sig-avatar"><img src="assets/brand/vohang-logo-circle.png" alt="Logo" /></div>'
                f"    </div>"
                f'    <div id="{sid}-rip" class="ui-ripple" style="left:1110px;top:528px;"></div>'
                f'    <div id="{sid}-cur" class="ui-cursor">{CURSOR_SVG}</div>'
                f"  </div>"
                f"</section>"
            )
            t_glide = round(s_start + 1.35, 3)
            t_text = round(s_start + 1.95, 3)
            t_click = round(s_start + 3.45, 3)
            t_bell = round(s_start + 4.35, 3)
            sfx_idx_a = len(sfx_tags) + 1
            sfx_tags.append(f'<audio id="sfx-{sfx_idx_a}" src="assets/sfx/soft_chime.wav" data-start="{s_start + 0.15:.2f}" data-duration="0.45" data-track-index="5" data-volume="0.55"></audio>')
            sfx_idx_b = len(sfx_tags) + 1
            sfx_tags.append(f'<audio id="sfx-{sfx_idx_b}" src="assets/sfx/ui_click.wav" data-start="{t_click:.2f}" data-duration="0.08" data-track-index="6" data-volume="0.65"></audio>')
            gsap_blocks.append(
                f"gsap.set('#{sid}-wm', {{ autoAlpha: 0, scale: 1.03 }});"
                f"gsap.set('#{sid}-logo', {{ autoAlpha: 0, scale: 0.45, rotation: -170, x: 0, y: 0 }});"
                f"gsap.set('#{sid}-logo .sig-ring-svg', {{ rotation: 0, transformOrigin: '50% 50%' }});"
                f"gsap.set('#{sid}-pill', {{ autoAlpha: 0, scaleX: 0.18, transformOrigin: '0% 50%' }});"
                f"gsap.set('#{sid}-line', {{ scaleX: 0, transformOrigin: '0% 50%' }});"
                f"gsap.set('#{sid}-name', {{ autoAlpha: 0, x: -18 }});"
                f"gsap.set('#{sid}-acts', {{ autoAlpha: 0, y: 8 }});"
                f"gsap.set('#{sid}-btn-done', {{ autoAlpha: 0 }});"
                f"gsap.set('#{sid}-cur', {{ autoAlpha: 0, x: 1320, y: 690 }});"
                f"gsap.set('#{sid}-rip', {{ autoAlpha: 0, scale: 0.35 }});"
                f"tl.to('#{sid}-wm', {{ autoAlpha: 1, scale: 1, duration: 0.70, ease: 'power2.out' }}, {s_start:.3f});"
                f"tl.to('#{sid}-logo', {{ autoAlpha: 1, scale: 1, rotation: 0, duration: 0.90, ease: 'back.out(1.35)' }}, {s_start + 0.06:.3f});"
                f"tl.to('#{sid}-logo .sig-ring-svg', {{ rotation: 210, duration: {max(2.5, s_dur - 0.3):.2f}, ease: 'none' }}, {s_start:.3f});"
                f"tl.to('#{sid}-logo', {{ x: -340, y: 0, scale: 0.64, duration: 0.72, ease: 'power3.inOut' }}, {t_glide:.3f});"
                f"tl.to('#{sid}-pill', {{ autoAlpha: 1, scaleX: 1, duration: 0.68, ease: 'power3.out' }}, {t_glide + 0.10:.3f});"
                f"tl.to('#{sid}-line', {{ scaleX: 1, duration: 0.48, ease: 'power2.out' }}, {t_text:.3f});"
                f"tl.to('#{sid}-name', {{ autoAlpha: 1, x: 0, duration: 0.46, ease: 'power2.out' }}, {t_text + 0.08:.3f});"
                f"tl.to('#{sid}-acts', {{ autoAlpha: 1, y: 0, duration: 0.38, ease: 'power2.out' }}, {t_text + 0.24:.3f});"
                f"tl.to('#{sid}-cur', {{ autoAlpha: 1, duration: 0.16 }}, {t_click - 0.55:.3f});"
                f"tl.to('#{sid}-cur', {{ x: 1110, y: 528, duration: 0.50, ease: 'power2.inOut' }}, {t_click - 0.52:.3f});"
                f"tl.to('#{sid}-rip', {{ autoAlpha: 0.95, scale: 1.45, duration: 0.34, ease: 'power2.out' }}, {t_click:.3f});"
                f"tl.to('#{sid}-rip', {{ autoAlpha: 0, duration: 0.20 }}, {t_click + 0.24:.3f});"
                f"tl.to('#{sid}-btn-done', {{ autoAlpha: 1, duration: 0.18 }}, {t_click + 0.05:.3f});"
                f"tl.to('#{sid}-cur', {{ x: 1250, y: 528, duration: 0.45, ease: 'power2.inOut' }}, {t_bell - 0.46:.3f});"
                f"tl.to('#{sid}-bell', {{ rotation: -20, color: '#FDE047', duration: 0.11, yoyo: true, repeat: 3, transformOrigin: '50% 15%' }}, {t_bell:.3f});"
                f"tl.to('#{sid}-cur', {{ autoAlpha: 0, y: 580, duration: 0.32 }}, {t_bell + 0.65:.3f});"
            )
        else:
            step_badge = esc(sc.get("step_badge", ""))
            step_title = esc(sc.get("step_title", ""))
            url_label = esc(sc.get("url_label", "docs.google.com/spreadsheets"))
            scr1 = Path(sc["screen_file"]).name
            scr2 = Path(sc["after_screen_file"]).name if sc.get("after_screen_file") else ""

            img2_html = (
                f'<img id="{sid}-img2" class="screen-img" src="assets/screens/{esc(scr2)}" alt="" style="opacity:0;" />'
                if scr2
                else ""
            )

            hl1 = sc.get("highlight_box")
            hl2 = sc.get("after_highlight_box")
            hl1_html = (
                f'<div id="{sid}-hl1" class="hl-box" style="left:{hl1["left"]}px;top:{hl1["top"]}px;width:{hl1["width"]}px;height:{hl1["height"]}px;"></div>'
                if hl1
                else ""
            )
            hl2_html = (
                f'<div id="{sid}-hl2" class="hl-box is-sun" style="left:{hl2["left"]}px;top:{hl2["top"]}px;width:{hl2["width"]}px;height:{hl2["height"]}px;"></div>'
                if hl2
                else ""
            )

            cur1 = sc.get("cursor")
            cur2 = sc.get("after_cursor")
            cur_html = ""
            if cur1 or cur2:
                rx = (cur1 or cur2)["to_x"]
                ry = (cur1 or cur2)["to_y"]
                cur_html = (
                    f'<div id="{sid}-rip" class="ui-ripple" style="left:{rx}px;top:{ry}px;"></div>'
                    f'<div id="{sid}-cur" class="ui-cursor">{CURSOR_SVG}</div>'
                )

            scene_sections.append(
                f'<section id="{sid}" class="clip" data-start="{s_start}" data-duration="{s_dur}" data-track-index="1">'
                f'  <div id="{sid}-hdr" class="active-step-bar">'
                f'    <span class="active-step-badge">{step_badge}</span>'
                f'    <span class="active-step-title">{step_title}</span>'
                f"  </div>"
                f'  <div id="{sid}-win" class="tutorial-window">'
                f'    <div class="win-bar">'
                f'      <div class="win-dots"><span style="background:#EF4444"></span><span style="background:#F59E0B"></span><span style="background:#22C55E"></span></div>'
                f'      <div class="win-url"><span class="win-https">HTTPS</span><span class="win-url-txt">{url_label}</span></div>'
                f'      <div class="win-pill">{step_badge}</div>'
                f"    </div>"
                f'    <div class="win-viewport">'
                f'      <div id="{sid}-cam" class="camera-rig">'
                f'        <img id="{sid}-img1" class="screen-img" src="assets/screens/{esc(scr1)}" alt="" />'
                f"        {img2_html}"
                f"        {hl1_html}"
                f"        {hl2_html}"
                f"        {cur_html}"
                f"      </div>"
                f"    </div>"
                f"  </div>"
                f"</section>"
            )

            gsap_blocks.append(
                f"gsap.fromTo('#{sid}-hdr', {{ autoAlpha: 0, y: -10 }}, {{ autoAlpha: 1, y: 0, duration: 0.30, ease: 'power2.out', immediateRender: false }}, {s_start:.3f});"
                f"gsap.fromTo('#{sid}-win', {{ autoAlpha: 0, y: 12 }}, {{ autoAlpha: 1, y: 0, duration: 0.34, ease: 'power2.out', immediateRender: false }}, {s_start:.3f});"
            )

            sw_at = float(sc.get("switch_at_offset_sec", round(s_dur * 0.52, 2)))
            if scr2:
                t_sw = round(s_start + sw_at, 3)
                gsap_blocks.append(
                    f"gsap.set('#{sid}-img2', {{ autoAlpha: 0 }});"
                    f"tl.to('#{sid}-img2', {{ autoAlpha: 1, duration: 0.32, ease: 'power2.inOut' }}, {t_sw:.3f});"
                )

            if hl1:
                gsap_blocks.append(
                    f"gsap.set('#{sid}-hl1', {{ autoAlpha: 0, scale: 0.97 }});"
                    f"tl.to('#{sid}-hl1', {{ autoAlpha: 1, scale: 1, duration: 0.30, ease: 'back.out(1.4)' }}, {s_start + 0.35:.3f});"
                )
                if scr2 or hl2:
                    t_hide1 = round(s_start + sw_at - 0.08, 3)
                    gsap_blocks.append(f"tl.to('#{sid}-hl1', {{ autoAlpha: 0, duration: 0.20 }}, {t_hide1:.3f});")

            if hl2:
                t_hl2 = round(s_start + sw_at + 0.16, 3)
                gsap_blocks.append(
                    f"gsap.set('#{sid}-hl2', {{ autoAlpha: 0, scale: 0.97 }});"
                    f"tl.to('#{sid}-hl2', {{ autoAlpha: 1, scale: 1, duration: 0.30, ease: 'back.out(1.4)' }}, {t_hl2:.3f});"
                )

            # Optional smooth zoom into focus region without clipping edges
            z = sc.get("zoom")
            if z:
                z_sc = float(z.get("scale", 1.18))
                zx = float(z.get("cx", 860))
                zy = float(z.get("cy", 432))
                z_at = round(s_start + float(z.get("at_offset_sec", 0.7)), 3)
                tx = max(1720 * (1 - z_sc), min(0.0, 860 - zx * z_sc))
                ty = max(864 * (1 - z_sc), min(0.0, 432 - zy * z_sc))
                gsap_blocks.append(
                    f"gsap.set('#{sid}-cam', {{ transformOrigin: '0% 0%', scale: 1, x: 0, y: 0 }});"
                    f"tl.to('#{sid}-cam', {{ scale: {z_sc:.3f}, x: {tx:.1f}, y: {ty:.1f}, duration: 0.75, ease: 'power2.inOut' }}, {z_at:.3f});"
                )
                if z.get("reset_at_offset_sec"):
                    t_res = round(s_start + float(z["reset_at_offset_sec"]), 3)
                    gsap_blocks.append(
                        f"tl.to('#{sid}-cam', {{ scale: 1, x: 0, y: 0, duration: 0.55, ease: 'power2.inOut' }}, {t_res:.3f});"
                    )

            if cur1 or cur2:
                c_init = cur1 or cur2
                gsap_blocks.append(
                    f"gsap.set('#{sid}-cur', {{ autoAlpha: 0, x: {c_init.get('from_x', 960)}, y: {c_init.get('from_y', 560)} }});"
                    f"gsap.set('#{sid}-rip', {{ autoAlpha: 0, scale: 0.35 }});"
                )
            for idx_c, c_obj in enumerate([x for x in (cur1, cur2) if x], start=1):
                t_clk = round(s_start + float(c_obj["click_offset_sec"]), 3)
                fx = float(c_obj.get("from_x", 960))
                fy = float(c_obj.get("from_y", 560))
                tx_c = float(c_obj["to_x"])
                ty_c = float(c_obj["to_y"])
                sfx_idx_c = len(sfx_tags) + 1
                sfx_tags.append(
                    f'<audio id="sfx-{sfx_idx_c}" src="assets/sfx/ui_click.wav" data-start="{t_clk:.2f}" data-duration="0.08" data-track-index="{5 + (idx_c % 2)}" data-volume="0.62"></audio>'
                )
                gsap_blocks.append(
                    f"tl.set('#{sid}-cur', {{ x: {fx}, y: {fy} }}, {max(s_start, t_clk - 0.60):.3f});"
                    f"tl.to('#{sid}-cur', {{ autoAlpha: 1, duration: 0.14 }}, {max(s_start, t_clk - 0.58):.3f});"
                    f"tl.to('#{sid}-cur', {{ x: {tx_c}, y: {ty_c}, duration: 0.50, ease: 'power2.inOut' }}, {max(s_start, t_clk - 0.54):.3f});"
                    f"tl.set('#{sid}-rip', {{ left: {tx_c}, top: {ty_c}, scale: 0.35, autoAlpha: 0 }}, {t_clk - 0.02:.3f});"
                    f"tl.to('#{sid}-rip', {{ autoAlpha: 0.95, scale: 1.5, duration: 0.32, ease: 'power2.out' }}, {t_clk:.3f});"
                    f"tl.to('#{sid}-rip', {{ autoAlpha: 0, duration: 0.18 }}, {t_clk + 0.24:.3f});"
                )

        # Single-sentence dynamic subtitles (only show the exact line currently spoken!)
        for idx_sub, sub in enumerate(sc.get("subtitles", []), start=1):
            sub_id = f"{sid}_sub{idx_sub}"
            st = round(float(sub["start"]), 3)
            sd = round(float(sub["duration"]), 3)
            txt = str(sub["text"]).strip()
            kw = str(sub.get("kw", "")).strip()
            sub_sections.append(
                f'<section id="{sub_id}" class="clip sub-clip" data-start="{st}" data-duration="{sd}" data-track-index="3">'
                f'  <div class="sub-pill"><span class="sub-dot"></span><span class="sub-txt">{highlight_kw_html(txt, kw)}</span></div>'
                f"</section>"
            )
            srt_entries.append(f"{srt_idx}\n{format_srt_ts(st)} --> {format_srt_ts(st + sd)}\n{txt}\n")
            srt_idx += 1

    vo_name = Path(meta["voiceover_file"]).name
    vo_start = float(meta.get("voiceover_start_sec", 0.15))
    vo_dur = round(min(total_dur - vo_start, float(meta.get("voiceover_duration_sec", total_dur - vo_start))), 2)

    html_doc = f"""<!doctype html>
<html lang="vi">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <title>{esc(meta.get("title", "Hướng dẫn 16:9 - Võ Hằng · Mẹ Xanh Lá"))}</title>
    <script src="assets/js/gsap.min.js"></script>
    <style>
      @font-face {{ font-family: "BeVietnamPro"; src: url("assets/fonts/BeVietnamPro-Regular.ttf") format("truetype"); font-weight: 400; font-display: block; }}
      @font-face {{ font-family: "BeVietnamPro"; src: url("assets/fonts/BeVietnamPro-Medium.ttf") format("truetype"); font-weight: 500; font-display: block; }}
      @font-face {{ font-family: "BeVietnamPro"; src: url("assets/fonts/BeVietnamPro-SemiBold.ttf") format("truetype"); font-weight: 600; font-display: block; }}
      @font-face {{ font-family: "BeVietnamPro"; src: url("assets/fonts/BeVietnamPro-Bold.ttf") format("truetype"); font-weight: 700; font-display: block; }}
      @font-face {{ font-family: "BeVietnamPro"; src: url("assets/fonts/BeVietnamPro-ExtraBold.ttf") format("truetype"); font-weight: 800; font-display: block; }}
      @font-face {{ font-family: "JetBrainsMono"; src: url("assets/fonts/JetBrainsMono.ttf") format("truetype"); font-weight: 500; font-display: block; }}
      @font-face {{ font-family: "Mali"; src: url("assets/fonts/Mali-Bold.ttf") format("truetype"); font-weight: 700; font-display: block; }}

      :root {{
        --linen: #F5F0E6;
        --card: #FCFBF7;
        --oat: #EDE6D6;
        --ink: #13221C;
        --forest: #1B4332;
        --muted: #4A5D52;
        --sprout: #16A34A;
        --sun: #FDE047;
        --sun-border: #CA8A04;
      }}

      * {{ box-sizing: border-box; margin: 0; padding: 0; }}
      html, body {{ width: 1920px; height: 1080px; overflow: hidden; background: var(--linen); color: var(--ink); font-family: "BeVietnamPro", sans-serif; }}
      #root {{ position: relative; width: 1920px; height: 1080px; background: var(--linen); overflow: hidden; }}

      .bg-grid {{
        position: absolute; inset: 0; pointer-events: none;
        background-image: linear-gradient(to right, rgba(27,67,50,0.045) 1px, transparent 1px), linear-gradient(to bottom, rgba(27,67,50,0.045) 1px, transparent 1px);
        background-size: 48px 48px;
      }}
      .progress-track {{ position: absolute; top: 0; left: 0; width: 1920px; height: 6px; background: rgba(27,67,50,0.10); z-index: 60; }}
      .progress-fill {{ width: 100%; height: 100%; background: var(--sprout); transform-origin: 0% 50%; }}
      .clip {{ position: absolute; inset: 0; width: 1920px; height: 1080px; pointer-events: none; }}

      /* Single Top-Left Circular Logo 1 (0 slogan, clean slide-out brand name) */
      #vh-top-brand {{
        position: absolute; top: 14px; left: 68px; z-index: 48;
        display: flex; align-items: center; pointer-events: none;
      }}
      #vh-top-logo {{
        width: 50px; height: 50px; border-radius: 50%; overflow: hidden;
        border: 2.5px solid var(--forest); outline: 2px solid var(--card);
        background: var(--card); box-shadow: 0 6px 16px rgba(27,67,50,0.16);
        z-index: 2; flex-shrink: 0;
      }}
      #vh-top-logo img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
      #vh-top-pill {{
        margin-left: -16px; padding: 7px 20px 7px 26px;
        border-radius: 0 999px 999px 0;
        background: var(--card); border: 2px solid rgba(27,67,50,0.26);
        box-shadow: 0 6px 16px rgba(27,67,50,0.10);
        transform-origin: 0% 50%; z-index: 1; opacity: 0;
      }}
      #vh-top-name {{
        font-size: 18px; font-weight: 800; color: var(--forest);
        letter-spacing: 0.02em; white-space: nowrap; display: block; opacity: 0;
      }}

      /* Active Step Header (Shows ONLY the current step being spoken - zero long step list!) */
      .active-step-bar {{
        position: absolute; top: 15px; right: 68px; height: 48px;
        display: inline-flex; align-items: center; gap: 14px;
        padding: 0 20px 0 8px; border-radius: 999px;
        background: var(--card); border: 2px solid rgba(27,67,50,0.22);
        box-shadow: 0 6px 18px rgba(27,67,50,0.08);
      }}
      .active-step-badge {{
        padding: 5px 15px; border-radius: 999px;
        background: var(--sun); border: 1.5px solid var(--sun-border);
        color: var(--ink); font-size: 16px; font-weight: 800; letter-spacing: 0.03em;
      }}
      .active-step-title {{
        font-size: 20px; font-weight: 800; color: var(--ink); white-space: nowrap;
      }}

      /* GIANT 16:9 Tutorial Window (1784x908 outer -> 1720x842/864 pure UI viewport!) */
      .tutorial-window {{
        position: absolute; left: 68px; top: 70px; width: 1784px; height: 912px;
        background: var(--card); border-radius: 22px;
        border: 2.5px solid rgba(27,67,50,0.28);
        box-shadow: 0 20px 48px rgba(27,67,50,0.13);
        padding: 6px 14px 10px 14px;
        display: flex; flex-direction: column; align-items: center; gap: 6px;
      }}
      .win-bar {{
        width: 1720px; height: 34px; padding: 0 12px;
        display: flex; align-items: center; gap: 12px;
        background: #EFE9DC; border-radius: 10px;
      }}
      .win-dots {{ display: flex; gap: 6px; }}
      .win-dots span {{ width: 10px; height: 10px; border-radius: 50%; display: block; }}
      .win-url {{
        flex: 1; height: 24px; padding: 0 10px; border-radius: 6px;
        background: #FFFFFF; border: 1px solid #CBD5E1;
        display: flex; align-items: center; gap: 8px;
      }}
      .win-https {{ font-size: 11px; font-weight: 800; padding: 1px 6px; border-radius: 4px; background: #DCFCE7; color: #15803D; }}
      .win-url-txt {{ font-family: "JetBrainsMono", monospace; font-size: 13.5px; color: #1E293B; }}
      .win-pill {{ font-size: 13px; font-weight: 800; color: var(--forest); }}

      .win-viewport {{
        position: relative; width: 1720px; height: 854px;
        border-radius: 14px; overflow: hidden;
        border: 1.5px solid rgba(27,67,50,0.18); background: #FFFFFF;
      }}
      .camera-rig {{ position: relative; width: 1720px; height: 864px; margin-top: -5px; background: #FFFFFF; }}
      .screen-img {{ position: absolute; inset: 0; width: 1720px; height: 864px; object-fit: cover; display: block; }}

      .hl-box {{
        position: absolute; border-radius: 14px;
        border: 4px solid var(--sprout);
        box-shadow: 0 0 0 5px rgba(253,224,71,0.68), 0 10px 26px rgba(22,163,74,0.22);
        pointer-events: none; z-index: 24;
      }}
      .hl-box.is-sun {{
        border-color: var(--sun-border);
        box-shadow: 0 0 0 5px rgba(253,224,71,0.80), 0 10px 28px rgba(202,138,4,0.28);
      }}
      .ui-cursor {{
        position: absolute; left: 0; top: 0; width: 44px; height: 44px;
        z-index: 36; pointer-events: none;
        filter: drop-shadow(0 6px 12px rgba(15,23,42,0.35));
      }}
      .ui-ripple {{
        position: absolute; width: 68px; height: 68px; margin-left: -34px; margin-top: -34px;
        border-radius: 50%; border: 4px solid var(--sprout); background: rgba(253,224,71,0.40);
        z-index: 34; opacity: 0; pointer-events: none;
      }}

      /* Bottom Active Single-Line Subtitle Bar (y=990..1062 -> NEVER covers the tutorial screen!) */
      .sub-clip {{ z-index: 50; }}
      .sub-pill {{
        position: absolute; left: 120px; right: 120px; top: 992px; height: 70px;
        padding: 0 32px; border-radius: 18px;
        background: var(--ink); border: 2.5px solid var(--sun);
        box-shadow: 0 12px 30px rgba(19,34,28,0.22);
        display: flex; align-items: center; justify-content: center; gap: 14px;
      }}
      .sub-dot {{ width: 10px; height: 10px; border-radius: 50%; background: var(--sun); flex-shrink: 0; }}
      .sub-txt {{ font-size: 27px; font-weight: 700; color: var(--card); text-align: center; white-space: nowrap; }}
      .sub-txt .kw {{
        background: var(--sun); color: var(--ink);
        padding: 2px 10px; border-radius: 8px; font-weight: 800;
      }}

      /* 16:9 Closing Brand Signature Outro (Spinning Logo 1 -> Pill Slide -> VÕ HẰNG · MẸ XANH LÁ, 0 slogan) */
      .sig-stage {{ position: absolute; inset: 0; width: 1920px; height: 1080px; pointer-events: none; }}
      .sig-wm-bg {{
        position: absolute; top: 170px; left: -100px; right: -100px;
        display: flex; flex-direction: column; align-items: center; gap: 12px; opacity: 0;
      }}
      .sig-wm-row {{
        font-size: 104px; font-weight: 800; letter-spacing: 0.08em; white-space: nowrap;
        color: transparent; -webkit-text-stroke: 2px rgba(27,67,50,0.075); line-height: 1.06;
      }}
      .sig-wm-row.is-mid {{ color: rgba(27,67,50,0.14); -webkit-text-stroke: 0px; }}
      .sig-logo-wrap {{
        position: absolute; left: 780px; top: 290px; width: 360px; height: 360px;
        display: flex; align-items: center; justify-content: center; z-index: 12;
      }}
      .sig-ring-svg {{ position: absolute; inset: 0; width: 360px; height: 360px; }}
      .sig-avatar {{
        width: 314px; height: 314px; border-radius: 50%; overflow: hidden;
        background: var(--card); border: 6px solid var(--card);
        box-shadow: 0 22px 50px rgba(19,34,28,0.22);
      }}
      .sig-avatar img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
      .sig-pill {{
        position: absolute; left: 560px; top: 372px; width: 880px; height: 196px;
        border-radius: 28px; background: #263E31; border: 3px solid #1B4332;
        box-shadow: 0 24px 54px rgba(19,34,28,0.22);
        display: flex; align-items: center; z-index: 8;
      }}
      .sig-pill-inner {{
        width: 100%; padding: 20px 44px 20px 185px;
        display: flex; flex-direction: column; justify-content: center; gap: 16px;
      }}
      .sig-name {{
        font-size: 42px; font-weight: 800; color: #FCFBF7;
        letter-spacing: 0.05em; white-space: nowrap; line-height: 1.15;
      }}
      .sig-line {{ width: 100%; height: 3px; background: rgba(253,224,71,0.75); border-radius: 2px; }}
      .sig-actions {{ display: flex; align-items: center; gap: 28px; padding-top: 2px; color: #EDE6D6; }}
      .sig-btn-wrap {{ position: relative; width: 196px; height: 46px; }}
      .sig-btn {{
        position: absolute; inset: 0; border-radius: 999px;
        background: #FCFBF7; color: #13221C;
        font-size: 18px; font-weight: 800; letter-spacing: 0.05em;
        display: flex; align-items: center; justify-content: center;
      }}
      .sig-btn.is-saved {{ background: var(--sun); color: #13221C; border: 2px solid var(--sun-border); }}
      .sig-ico {{ width: 30px; height: 30px; color: #FCFBF7; flex-shrink: 0; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-width="1920" data-height="1080" data-duration="{total_dur}">
      <div class="bg-grid"></div>
      <div class="progress-track"><div id="progress-fill" class="progress-fill"></div></div>

      <div id="vh-top-brand">
        <div id="vh-top-logo"><img src="assets/brand/vohang-logo-circle.png" alt="Logo" /></div>
        <div id="vh-top-pill"><span id="vh-top-name">{esc(brand_name)}</span></div>
      </div>

      {"".join(scene_sections)}
      {"".join(sub_sections)}

      <audio id="aud-voice" src="assets/audio/{esc(vo_name)}" data-start="{vo_start:.2f}" data-duration="{vo_dur:.2f}" data-track-index="2" data-volume="1.0"></audio>
      <audio id="aud-bgm" src="assets/audio/bgm_warm.wav" data-start="0" data-duration="{total_dur:.2f}" data-track-index="4" data-volume="0.18"></audio>
      {"".join(sfx_tags)}
    </div>

    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      gsap.set("#progress-fill", {{ scaleX: 0 }});
      tl.to("#progress-fill", {{ scaleX: 1, duration: {total_dur}, ease: "none" }}, 0);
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
            {
                "name": sb_path.parent.name,
                "entry": "index.html",
                "fps": 30,
                "width": 1920,
                "height": 1080,
                "duration": total_dur,
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    srt_file = hf_dir / "phu-de.srt"
    srt_file.unlink(missing_ok=True)
    srt_file.write_text("\n".join(srt_entries), encoding="utf-8")
    print(f"[COMPILED 16:9] {idx_file} (duration={total_dur}s, scenes={len(sb['scenes'])})")
    return hf_dir


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--storyboard", required=True)
    args = ap.parse_args()
    compile_project(Path(args.storyboard).resolve())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
