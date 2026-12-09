#!/usr/bin/env python3
"""Compile a Stripped-Down Minimalist Morning-Sun 9:16 (1080x1920 @ 30fps) Facebook Reels tutorial composition
with Dual Safe-Zone (Facebook Feed 4:5 + Full-Screen Reels) and Screen-Studio smooth zoom:
- Strictly 4 visual elements during tutorial scenes (NO progress bar, NO top-left small logo, NO hard card border):
  1. Bright Morning-Sun sunlit gradient background (#FFFDF7 -> #FAF1DC).
  2. Clean single-line step typography (#1E563F) at top of safe zone.
  3. Borderless 100% real-screenshot card with soft sunlit drop shadow + single Morning-Sun Gold (#D98A1A) focus box.
  4. Clean Forest-Emerald subtitle pill (#1A4D38) with cream-white text (#FFFDF7), zero borders or stripes.
- Dual Safe-Zone lock: ALL visible content sits inside y=290..1440, x=60..940 so nothing is cropped
  on Facebook News Feed (4:5) AND nothing is covered by Reels top header (220px), bottom caption (450px),
  or right action rail (140px).
- Audio: 0% BGM by default for tutorial Reels (clean user voice + subtle click/tick SFX + soft chime at outro).
- Closing signature: Logo 1 + VÕ HẰNG · MẸ XANH LÁ (0 slogan) appears ONCE at the end as the brand signature.
"""
import argparse
import html
import json
import shutil
import wave
from pathlib import Path

STUDIO_DIR = Path(__file__).resolve().parent.parent
RESOURCES_DIR = STUDIO_DIR / "resources"

VIEW_W = 880
VIEW_H = 910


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


CURSOR_SVG = (
    '<svg viewBox="0 0 36 36" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<path d="M7 4L29 16.5L18.2 19.8L13.5 30.5L7 4Z" fill="#1B4332" stroke="#FCFBF7" stroke-width="2.6" stroke-linejoin="round"/>'
    "</svg>"
)


def compile_project(sb_path: Path) -> Path:
    sb = json.loads(sb_path.read_text(encoding="utf-8"))
    project_dir = sb_path.parent
    hf_dir = project_dir / "hf_build"
    assets_dir = hf_dir / "assets"
    for sub in ("fonts", "js", "brand", "screens", "audio", "sfx"):
        (assets_dir / sub).mkdir(parents=True, exist_ok=True)

    for f_font in (RESOURCES_DIR / "fonts").glob("*.ttf"):
        copy_if_needed(f_font, assets_dir / "fonts" / f_font.name)
    copy_if_needed(RESOURCES_DIR / "js" / "gsap.min.js", assets_dir / "js" / "gsap.min.js")
    logo_src = RESOURCES_DIR / "brand" / "vohang-logo-circle.png"
    if not logo_src.exists():
        logo_src = RESOURCES_DIR / "brand" / "emblem.png"
    copy_if_needed(logo_src, assets_dir / "brand" / "vohang-logo-circle.png")
    ensure_minimal_sfx(assets_dir / "sfx")

    meta = sb["meta"]
    total_dur = round(float(meta["duration_sec"]), 2)
    brand_name = meta.get("brand_name", "Võ Hằng · Mẹ Xanh Lá")

    vo_rel = meta.get("voiceover_file", "")
    has_voice = False
    vo_name = ""
    if vo_rel:
        vo_src = (project_dir / vo_rel).resolve()
        if vo_src.exists():
            copy_if_needed(vo_src, assets_dir / "audio" / vo_src.name)
            vo_name = vo_src.name
            has_voice = True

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
                f'      <div class="sig-wm-row is-mid">{sig_title} &middot; {sig_title}</div>'
                f'      <div class="sig-wm-row">{sig_title} &middot; {sig_title}</div>'
                f"    </div>"
                f'    <div id="{sid}-pill" class="sig-pill">'
                f'      <div class="sig-pill-inner">'
                f'        <div id="{sid}-name" class="sig-name">{sig_title}</div>'
                f'        <div id="{sid}-line" class="sig-line"></div>'
                f'        <div id="{sid}-acts" class="sig-actions">'
                f'          <div class="sig-btn-wrap">'
                f'            <div id="{sid}-btn-idle" class="sig-btn">{sig_save}</div>'
                f'            <div id="{sid}-btn-done" class="sig-btn is-saved">{sig_saved}</div>'
                f"          </div>"
                f'          <svg id="{sid}-bell" class="sig-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.73 21a2 2 0 0 1-3.46 0"/></svg>'
                f'          <span class="sig-sep"></span>'
                f'          <div class="sig-socials">'
                f'            <span class="sig-soc-badge" title="Facebook">'
                f'              <svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor"><path d="M14 13.5h2.5l1-4H14v-2c0-1.03 0-2 2-2h1.5V2.14c-.326-.043-1.557-.14-2.857-.14C11.928 2 10 3.657 10 6.7v2.8H7v4h3V22h4v-8.5z"/></svg>'
                f"            </span>"
                f'            <span class="sig-soc-badge" title="Zalo">'
                f'              <span class="sig-zalo-txt">Zalo</span>'
                f"            </span>"
                f"          </div>"
                f"        </div>"
                f"      </div>"
                f"    </div>"
                f'    <div id="{sid}-logo" class="sig-logo-wrap">'
                f'      <svg class="sig-ring-svg" viewBox="0 0 320 320">'
                f'        <circle cx="160" cy="160" r="150" fill="none" stroke="#1B4332" stroke-width="4" stroke-dasharray="80 22 36 22"/>'
                f"      </svg>"
                f'      <div class="sig-avatar"><img src="assets/brand/vohang-logo-circle.png" alt="Logo" /></div>'
                f"    </div>"
                f'    <div id="{sid}-rip" class="ui-ripple" style="left:456px;top:874px;"></div>'
                f'    <div id="{sid}-cur" class="ui-cursor">{CURSOR_SVG}</div>'
                f"  </div>"
                f"</section>"
            )
            t_glide = round(s_start + 0.95, 3)
            t_text = round(s_start + 1.45, 3)
            t_click = round(s_start + 2.65, 3)
            t_bell = round(s_start + 3.40, 3)
            sfx_tags.append(f'<audio id="sfx-{len(sfx_tags)+1}" src="assets/sfx/soft_chime.wav" data-start="{s_start + 0.10:.2f}" data-duration="0.42" data-track-index="5" data-volume="0.50"></audio>')
            sfx_tags.append(f'<audio id="sfx-{len(sfx_tags)+1}" src="assets/sfx/ui_click.wav" data-start="{t_click:.2f}" data-duration="0.065" data-track-index="6" data-volume="0.58"></audio>')
            gsap_blocks.append(
                f"gsap.set('#{sid}-wm', {{ autoAlpha: 0, scale: 1.02 }});"
                f"gsap.set('#{sid}-logo', {{ autoAlpha: 0, scale: 0.48, rotation: -160, x: 0, y: 0 }});"
                f"gsap.set('#{sid}-logo .sig-ring-svg', {{ rotation: 0, transformOrigin: '50% 50%' }});"
                f"gsap.set('#{sid}-pill', {{ autoAlpha: 0, scaleX: 0.16, transformOrigin: '0% 50%' }});"
                f"gsap.set('#{sid}-line', {{ scaleX: 0, transformOrigin: '0% 50%' }});"
                f"gsap.set('#{sid}-name', {{ autoAlpha: 0, x: -14 }});"
                f"gsap.set('#{sid}-acts', {{ autoAlpha: 0, y: 6 }});"
                f"gsap.set('#{sid}-btn-done', {{ autoAlpha: 0 }});"
                f"gsap.set('#{sid}-cur', {{ autoAlpha: 0, x: 640, y: 1020 }});"
                f"gsap.set('#{sid}-rip', {{ autoAlpha: 0, scale: 0.35 }});"
                f"tl.to('#{sid}-wm', {{ autoAlpha: 1, scale: 1, duration: 0.55, ease: 'power2.out' }}, {s_start:.3f});"
                f"tl.to('#{sid}-logo', {{ autoAlpha: 1, scale: 1, rotation: 0, duration: 0.72, ease: 'back.out(1.3)' }}, {s_start + 0.05:.3f});"
                f"tl.to('#{sid}-logo .sig-ring-svg', {{ rotation: 180, duration: {max(2.0, s_dur - 0.2):.2f}, ease: 'none' }}, {s_start:.3f});"
                f"tl.to('#{sid}-logo', {{ x: -292, y: 0, scale: 0.62, duration: 0.62, ease: 'power3.inOut' }}, {t_glide:.3f});"
                f"tl.to('#{sid}-pill', {{ autoAlpha: 1, scaleX: 1, duration: 0.58, ease: 'power3.out' }}, {t_glide + 0.08:.3f});"
                f"tl.to('#{sid}-line', {{ scaleX: 1, duration: 0.42, ease: 'power2.out' }}, {t_text:.3f});"
                f"tl.to('#{sid}-name', {{ autoAlpha: 1, x: 0, duration: 0.40, ease: 'power2.out' }}, {t_text + 0.06:.3f});"
                f"tl.to('#{sid}-acts', {{ autoAlpha: 1, y: 0, duration: 0.34, ease: 'power2.out' }}, {t_text + 0.20:.3f});"
                f"tl.to('#{sid}-cur', {{ autoAlpha: 1, duration: 0.14 }}, {t_click - 0.48:.3f});"
                f"tl.to('#{sid}-cur', {{ x: 456, y: 874, duration: 0.44, ease: 'power2.inOut' }}, {t_click - 0.45:.3f});"
                f"tl.to('#{sid}-rip', {{ autoAlpha: 0.9, scale: 1.4, duration: 0.30, ease: 'power2.out' }}, {t_click:.3f});"
                f"tl.to('#{sid}-rip', {{ autoAlpha: 0, duration: 0.18 }}, {t_click + 0.22:.3f});"
                f"tl.to('#{sid}-btn-done', {{ autoAlpha: 1, duration: 0.16 }}, {t_click + 0.04:.3f});"
                f"tl.to('#{sid}-cur', {{ x: 586, y: 874, duration: 0.38, ease: 'power2.inOut' }}, {t_bell - 0.40:.3f});"
                f"tl.to('#{sid}-bell', {{ rotation: -18, duration: 0.10, yoyo: true, repeat: 3, transformOrigin: '50% 15%' }}, {t_bell:.3f});"
                f"tl.to('#{sid}-cur', {{ autoAlpha: 0, y: 920, duration: 0.28 }}, {t_bell + 0.55:.3f});"
            )
        else:
            step_label = esc(sc.get("step_label", ""))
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
                f'<div id="{sid}-hl2" class="hl-box" style="left:{hl2["left"]}px;top:{hl2["top"]}px;width:{hl2["width"]}px;height:{hl2["height"]}px;"></div>'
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
                f'  <div id="{sid}-lbl" class="step-label-line">{step_label}</div>'
                f'  <div id="{sid}-stage" class="minimal-stage">'
                f'    <div id="{sid}-cam" class="camera-rig">'
                f'      <img id="{sid}-img1" class="screen-img" src="assets/screens/{esc(scr1)}" alt="" />'
                f"      {img2_html}"
                f"      {hl1_html}"
                f"      {hl2_html}"
                f"      {cur_html}"
                f"    </div>"
                f"  </div>"
                f"</section>"
            )

            gsap_blocks.append(
                f"gsap.fromTo('#{sid}-lbl', {{ autoAlpha: 0, y: -6 }}, {{ autoAlpha: 1, y: 0, duration: 0.26, ease: 'power2.out', immediateRender: false }}, {s_start:.3f});"
                f"gsap.fromTo('#{sid}-stage', {{ autoAlpha: 0, y: 10 }}, {{ autoAlpha: 1, y: 0, duration: 0.30, ease: 'power2.out', immediateRender: false }}, {s_start:.3f});"
            )

            sw_at = float(sc.get("switch_at_offset_sec", round(s_dur * 0.50, 2)))
            if scr2:
                t_sw = round(s_start + sw_at, 3)
                gsap_blocks.append(
                    f"gsap.set('#{sid}-img2', {{ autoAlpha: 0 }});"
                    f"tl.to('#{sid}-img2', {{ autoAlpha: 1, duration: 0.28, ease: 'power2.inOut' }}, {t_sw:.3f});"
                )

            if hl1:
                gsap_blocks.append(
                    f"gsap.set('#{sid}-hl1', {{ autoAlpha: 0, scale: 0.97 }});"
                    f"tl.to('#{sid}-hl1', {{ autoAlpha: 1, scale: 1, duration: 0.28, ease: 'power2.out' }}, {s_start + 0.30:.3f});"
                )
                if scr2 or hl2:
                    gsap_blocks.append(f"tl.to('#{sid}-hl1', {{ autoAlpha: 0, duration: 0.18 }}, {round(s_start + sw_at - 0.08, 3):.3f});")

            if hl2:
                gsap_blocks.append(
                    f"gsap.set('#{sid}-hl2', {{ autoAlpha: 0, scale: 0.97 }});"
                    f"tl.to('#{sid}-hl2', {{ autoAlpha: 1, scale: 1, duration: 0.28, ease: 'power2.out' }}, {round(s_start + sw_at + 0.16, 3):.3f});"
                )

            # Screen-Studio Smooth Zoom (1s overview -> smooth zoom into exact button -> optional reset)
            z = sc.get("zoom")
            if z:
                z_sc = float(z.get("scale", 1.45))
                zx = float(z.get("cx", VIEW_W / 2))
                zy = float(z.get("cy", VIEW_H / 2))
                z_at = round(s_start + float(z.get("at_offset_sec", 1.0)), 3)
                tx = max(VIEW_W * (1 - z_sc), min(0.0, (VIEW_W / 2) - zx * z_sc))
                ty = max(VIEW_H * (1 - z_sc), min(0.0, (VIEW_H / 2) - zy * z_sc))
                gsap_blocks.append(
                    f"gsap.set('#{sid}-cam', {{ transformOrigin: '0% 0%', scale: 1, x: 0, y: 0 }});"
                    f"tl.to('#{sid}-cam', {{ scale: {z_sc:.3f}, x: {tx:.1f}, y: {ty:.1f}, duration: 0.72, ease: 'power2.inOut' }}, {z_at:.3f});"
                )
                if z.get("reset_at_offset_sec"):
                    t_res = round(s_start + float(z["reset_at_offset_sec"]), 3)
                    gsap_blocks.append(
                        f"tl.to('#{sid}-cam', {{ scale: 1, x: 0, y: 0, duration: 0.55, ease: 'power2.inOut' }}, {t_res:.3f});"
                    )

            if cur1 or cur2:
                c_init = cur1 or cur2
                gsap_blocks.append(
                    f"gsap.set('#{sid}-cur', {{ autoAlpha: 0, x: {c_init.get('from_x', 480)}, y: {c_init.get('from_y', 560)} }});"
                    f"gsap.set('#{sid}-rip', {{ autoAlpha: 0, scale: 0.35 }});"
                )
            for idx_c, c_obj in enumerate([x for x in (cur1, cur2) if x], start=1):
                t_clk = round(s_start + float(c_obj["click_offset_sec"]), 3)
                fx = float(c_obj.get("from_x", 480))
                fy = float(c_obj.get("from_y", 560))
                tx_c = float(c_obj["to_x"])
                ty_c = float(c_obj["to_y"])
                sfx_tags.append(
                    f'<audio id="sfx-{len(sfx_tags)+1}" src="assets/sfx/ui_click.wav" data-start="{t_clk:.2f}" data-duration="0.065" data-track-index="{5 + (idx_c % 2)}" data-volume="0.58"></audio>'
                )
                gsap_blocks.append(
                    f"tl.set('#{sid}-cur', {{ x: {fx}, y: {fy} }}, {max(s_start, t_clk - 0.56):.3f});"
                    f"tl.to('#{sid}-cur', {{ autoAlpha: 1, duration: 0.14 }}, {max(s_start, t_clk - 0.54):.3f});"
                    f"tl.to('#{sid}-cur', {{ x: {tx_c}, y: {ty_c}, duration: 0.46, ease: 'power2.inOut' }}, {max(s_start, t_clk - 0.50):.3f});"
                    f"tl.set('#{sid}-rip', {{ left: {tx_c}, top: {ty_c}, scale: 0.35, autoAlpha: 0 }}, {t_clk - 0.02:.3f});"
                    f"tl.to('#{sid}-rip', {{ autoAlpha: 0.90, scale: 1.45, duration: 0.30, ease: 'power2.out' }}, {t_clk:.3f});"
                    f"tl.to('#{sid}-rip', {{ autoAlpha: 0, duration: 0.18 }}, {t_clk + 0.22:.3f});"
                )

        # Short crisp subtitles inside Dual Safe-Zone (y=1304..1416 -> always visible on Feed 4:5 & above Reels 450px bottom!)
        for idx_sub, sub in enumerate(sc.get("subtitles", []), start=1):
            sub_id = f"{sid}_sub{idx_sub}"
            st = round(float(sub["start"]), 3)
            sd = round(float(sub["duration"]), 3)
            txt = str(sub["text"]).strip()
            sub_sections.append(
                f'<section id="{sub_id}" class="clip sub-clip" data-start="{st}" data-duration="{sd}" data-track-index="3">'
                f'  <div class="sub-pill"><span class="sub-txt">{esc(txt)}</span></div>'
                f"</section>"
            )
            srt_entries.append(f"{srt_idx}\n{format_srt_ts(st)} --> {format_srt_ts(st + sd)}\n{txt}\n")
            srt_idx += 1

    vo_start = float(meta.get("voiceover_start_sec", 0.15))
    vo_dur = round(min(total_dur - vo_start, float(meta.get("voiceover_duration_sec", total_dur - vo_start))), 2)
    voice_tag = (
        f'<audio id="aud-voice" src="assets/audio/{esc(vo_name)}" data-start="{vo_start:.2f}" data-duration="{vo_dur:.2f}" data-track-index="2" data-volume="1.0"></audio>'
        if has_voice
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
        --sun-top: #FFFDF7;
        --sun-bot: #FAF1DC;
        --card: #FFFDF7;
        --ink: #13221C;
        --forest: #1A4D38;
        --step-green: #1E563F;
        --sun-gold: #D98A1A;
        --muted: #4A5D52;
      }}

      * {{ box-sizing: border-box; margin: 0; padding: 0; }}
      html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: linear-gradient(180deg, var(--sun-top) 0%, var(--sun-bot) 100%); color: var(--ink); font-family: "BeVietnamPro", sans-serif; }}
      #root {{ position: relative; width: 1080px; height: 1920px; background: linear-gradient(180deg, var(--sun-top) 0%, var(--sun-bot) 100%); overflow: hidden; }}

      .clip {{ position: absolute; inset: 0; width: 1080px; height: 1920px; pointer-events: none; }}

      /* Minimalist Step Label ONLY (NO progress bar, NO top logo, NO colored pill) */
      .step-label-line {{
        position: absolute; top: 314px; left: 60px; width: 880px; height: 38px;
        font-size: 26px; font-weight: 800; color: var(--step-green);
        letter-spacing: -0.01em; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
        display: flex; align-items: center;
      }}

      /* Borderless Floating Tutorial Stage inside Dual Safe Zone (x=60..940, y=366..1276) */
      .minimal-stage {{
        position: absolute; left: 60px; top: 366px; width: 880px; height: 910px;
        border-radius: 24px; overflow: hidden;
        background: #FFFFFF;
        border: none;
        box-shadow: 0 22px 54px rgba(138,104,42,0.14), 0 4px 14px rgba(26,77,56,0.06);
      }}
      .camera-rig {{ position: relative; width: 880px; height: 910px; background: #FFFFFF; }}
      .screen-img {{ position: absolute; inset: 0; width: 880px; height: 910px; object-fit: cover; display: block; }}

      /* Single Morning-Sun Gold focus box (the ONLY warm visual accent on screen) */
      .hl-box {{
        position: absolute; border-radius: 12px;
        border: 4px solid var(--sun-gold);
        background: rgba(217,138,26,0.10);
        box-shadow: 0 0 0 4px rgba(217,138,26,0.18);
        pointer-events: none; z-index: 24;
      }}
      .ui-cursor {{
        position: absolute; left: 0; top: 0; width: 42px; height: 42px;
        z-index: 36; pointer-events: none;
        filter: drop-shadow(0 5px 10px rgba(19,34,28,0.30));
      }}
      .ui-ripple {{
        position: absolute; width: 64px; height: 64px; margin-left: -32px; margin-top: -32px;
        border-radius: 50%; border: 3.5px solid var(--sun-gold); background: rgba(217,138,26,0.18);
        z-index: 34; opacity: 0; pointer-events: none;
      }}

      /* Clean Minimal Subtitle inside Dual Safe Zone (y=1304..1414, zero border or stripe) */
      .sub-clip {{ z-index: 50; }}
      .sub-pill {{
        position: absolute; left: 60px; top: 1304px; width: 880px; min-height: 78px;
        padding: 16px 28px; border-radius: 18px;
        background: var(--forest);
        box-shadow: 0 12px 28px rgba(26,77,56,0.18);
        display: flex; align-items: center; justify-content: center;
      }}
      .sub-txt {{
        font-size: 31px; font-weight: 700; line-height: 1.32;
        color: var(--card); text-align: center;
      }}

      /* Minimalist Closing Signature centered inside Dual Safe Zone (y=620..1040) */
      .sig-stage {{ position: absolute; inset: 0; width: 1080px; height: 1920px; pointer-events: none; }}
      .sig-wm-bg {{
        position: absolute; top: 680px; left: -80px; right: -80px;
        display: flex; flex-direction: column; align-items: center; gap: 12px; opacity: 0;
      }}
      .sig-wm-row {{
        font-size: 76px; font-weight: 800; letter-spacing: 0.08em; white-space: nowrap;
        color: transparent; -webkit-text-stroke: 1.5px rgba(27,67,50,0.075); line-height: 1.06;
      }}
      .sig-wm-row.is-mid {{ color: rgba(27,67,50,0.12); -webkit-text-stroke: 0px; }}
      .sig-logo-wrap {{
        position: absolute; left: 340px; top: 670px; width: 320px; height: 320px;
        display: flex; align-items: center; justify-content: center; z-index: 12;
      }}
      .sig-ring-svg {{ position: absolute; inset: 0; width: 320px; height: 320px; }}
      .sig-avatar {{
        width: 280px; height: 280px; border-radius: 50%; overflow: hidden;
        background: var(--card); border: 5px solid var(--card);
        box-shadow: 0 18px 42px rgba(19,34,28,0.18);
      }}
      .sig-avatar img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
      .sig-pill {{
        position: absolute; left: 210px; top: 744px; width: 720px; height: 172px;
        border-radius: 24px; background: var(--forest);
        box-shadow: 0 20px 44px rgba(19,34,28,0.18);
        display: flex; align-items: center; z-index: 8;
      }}
      .sig-pill-inner {{
        width: 100%; padding: 18px 34px 18px 146px;
        display: flex; flex-direction: column; justify-content: center; gap: 14px;
      }}
      .sig-name {{
        font-size: 33px; font-weight: 800; color: var(--card);
        letter-spacing: 0.05em; white-space: nowrap; line-height: 1.15;
      }}
      .sig-line {{ width: 100%; height: 2px; background: rgba(245,240,230,0.45); border-radius: 2px; }}
      .sig-actions {{ display: flex; align-items: center; gap: 20px; color: var(--card); }}
      .sig-sep {{ width: 1.5px; height: 26px; background: rgba(255,253,247,0.34); border-radius: 2px; }}
      .sig-socials {{ display: flex; align-items: center; gap: 14px; color: var(--card); }}
      .sig-soc-badge {{
        width: 36px; height: 36px; border-radius: 10px;
        border: 1.8px solid rgba(255,253,247,0.82);
        display: inline-flex; align-items: center; justify-content: center;
        color: var(--card);
      }}
      .sig-zalo-txt {{
        font-size: 12px; font-weight: 800; letter-spacing: -0.02em; line-height: 1;
        color: var(--card);
      }}
      .sig-btn-wrap {{ position: relative; width: 176px; height: 42px; }}
      .sig-btn {{
        position: absolute; inset: 0; border-radius: 999px;
        background: var(--card); color: var(--ink);
        font-size: 16px; font-weight: 800; letter-spacing: 0.05em;
        display: flex; align-items: center; justify-content: center;
      }}
      .sig-btn.is-saved {{ background: #EDE6D6; color: var(--forest); border: 2px solid var(--card); }}
      .sig-ico {{ width: 26px; height: 26px; color: var(--card); flex-shrink: 0; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-width="1080" data-height="1920" data-duration="{total_dur}">
      {"".join(scene_sections)}
      {"".join(sub_sections)}

      {voice_tag}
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
            {
                "name": sb_path.parent.name,
                "entry": "index.html",
                "fps": 30,
                "width": 1080,
                "height": 1920,
                "duration": total_dur,
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    srt_file = hf_dir / "phu-de.srt"
    srt_file.unlink(missing_ok=True)
    srt_file.write_text("\n".join(srt_entries), encoding="utf-8")
    print(f"[COMPILED MINIMAL 9:16] {idx_file} (duration={total_dur}s, scenes={len(sb['scenes'])}, 0% BGM)")
    return hf_dir


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--storyboard", required=True)
    args = ap.parse_args()
    compile_project(Path(args.storyboard).resolve())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
