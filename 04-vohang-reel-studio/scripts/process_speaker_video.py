#!/usr/bin/env python3
"""Speaker video processor: stitch clean takes, denoise voice (-16 LUFS), and apply beauty filter.

Supports two filter engines configured via JSON presets in `resources/filters/` or Drive:
  - `ffmpeg_lut`: Fast (~3s) 3D LUT (`.cube`) + warm luma denoise via FFmpeg.
  - `mediapipe_makeup`: Sequential `static_image_mode=True` MediaPipe SelfieSegmentation
    (flyaway hair tidying) + 5-layer FaceMesh natural makeup (preserving white teeth).
"""
import argparse
import json
import subprocess
from pathlib import Path

STUDIO_ROOT = Path(__file__).resolve().parent.parent
FILTERS_DIR = STUDIO_ROOT / "resources" / "filters"

FACE_OVAL = [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109]
LIPS_OUTER = [61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, 409, 270, 269, 267, 0, 37, 39, 40, 185]
LIPS_INNER = [78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308, 415, 310, 311, 312, 13, 82, 81, 80, 191]
LEFT_EYE = [33, 246, 161, 160, 159, 158, 157, 173, 133, 155, 154, 153, 145, 144, 163, 7]
RIGHT_EYE = [362, 398, 384, 385, 386, 387, 388, 466, 263, 249, 390, 373, 374, 380, 381, 382]
LEFT_CHEEK = [116, 117, 118, 101, 205, 187, 123]
RIGHT_CHEEK = [345, 346, 347, 330, 425, 411, 352]


def load_filter_preset(preset_name: str) -> dict:
    cand = Path(preset_name)
    if not cand.exists():
        cand = FILTERS_DIR / (preset_name if preset_name.endswith(".json") else f"{preset_name}.json")
    if cand.exists():
        return json.loads(cand.read_text(encoding="utf-8"))
    return {
        "id": "01_Moc_Sang_Am_Nhanh",
        "engine": "ffmpeg_lut",
        "lut_file": "Warm_Morning_Linen.cube",
        "denoise_luma": 2.4,
        "brightness": 0.025,
        "contrast": 1.03,
        "saturation": 1.05,
    }


def stitch_and_denoise(raw_video: Path, keep_segments: list[dict], media_dir: Path) -> tuple[Path, Path]:
    media_dir.mkdir(parents=True, exist_ok=True)
    stitched_vid = media_dir / "_stitched_vid.mp4"
    stitched_aud = media_dir / "_stitched_aud.wav"
    voice_clean = media_dir / "voice_clean.wav"

    v_parts = []
    a_parts = []
    concat_in = []
    for idx, seg in enumerate(keep_segments):
        s = float(seg["raw_start"])
        e = float(seg["raw_end"])
        v_parts.append(f"[0:v]trim=start={s:.3f}:end={e:.3f},setpts=PTS-STARTPTS,fps=30[v{idx}];")
        a_parts.append(
            f"[0:a]atrim=start={s:.3f}:end={e:.3f},asetpts=PTS-STARTPTS,"
            f"afade=t=in:st=0:d=0.03,afade=t=out:st={max(0.05, e - s - 0.04):.3f}:d=0.04[a{idx}];"
        )
        concat_in.append(f"[v{idx}][a{idx}]")

    fc = "".join(v_parts) + "".join(a_parts) + "".join(concat_in) + f"concat=n={len(keep_segments)}:v=1:a=1[outv][outa]"
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(raw_video),
            "-filter_complex", fc,
            "-map", "[outv]", "-c:v", "libx264", "-preset", "fast", "-crf", "15", str(stitched_vid),
            "-map", "[outa]", "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", str(stitched_aud),
            "-loglevel", "error",
        ],
        check=True,
    )

    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(stitched_aud),
            "-af", "highpass=f=85,lowpass=f=11500,afftdn=nr=14:nf=-28,loudnorm=I=-16:TP=-1.5:LRA=11",
            "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le",
            str(voice_clean), "-loglevel", "error",
        ],
        check=True,
    )
    return stitched_vid, voice_clean


def apply_ffmpeg_lut_filter(stitched_vid: Path, cfg: dict, out_video: Path) -> None:
    lut_name = cfg.get("lut_file", "Warm_Morning_Linen.cube")
    lut_path = FILTERS_DIR / lut_name
    luma = float(cfg.get("denoise_luma", 2.4))
    br = float(cfg.get("brightness", 0.025))
    ct = float(cfg.get("contrast", 1.03))
    sat = float(cfg.get("saturation", 1.05))

    vf_parts = [f"hqdn3d={luma:.1f}:1.8:3.0:2.5"]
    if lut_path.exists():
        # Escape Windows drive colon for FFmpeg filtergraph
        esc_lut = str(lut_path).replace("\\", "/").replace(":", "\\:")
        vf_parts.append(f"lut3d=file='{esc_lut}'")
    vf_parts.append(f"eq=brightness={br:.3f}:contrast={ct:.3f}:saturation={sat:.3f}")
    vf_parts.append("fps=30,format=yuv420p")

    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(stitched_vid),
            "-vf", ",".join(vf_parts),
            "-an", "-c:v", "libx264", "-preset", "fast", "-crf", "16",
            str(out_video), "-loglevel", "error",
        ],
        check=True,
    )


def apply_mediapipe_makeup_seq(stitched_vid: Path, cfg: dict, out_video: Path) -> None:
    """Sequential static_image_mode=True MediaPipe beauty pass (prevents TFLite XNNPACK deadlock on Windows)."""
    import cv2
    import mediapipe as mp
    import numpy as np

    cap = cv2.VideoCapture(str(stitched_vid))
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    tmp_avi = out_video.with_suffix(".tmp.avi")
    writer = cv2.VideoWriter(str(tmp_avi), cv2.VideoWriter_fourcc(*"MJPG"), 30.0, (w, h))

    seg_model = mp.solutions.selfie_segmentation.SelfieSegmentation(model_selection=1)
    mesh_model = mp.solutions.face_mesh.FaceMesh(
        static_image_mode=True, max_num_faces=1, refine_landmarks=True, min_detection_confidence=0.4
    )

    seg_thr = float(cfg.get("hair_seg_threshold", 0.63))
    skin_smooth = float(cfg.get("skin_smooth", 0.55))
    lip_a = float(cfg.get("lip_a_boost", 12.0))
    lip_b = float(cfg.get("lip_b_boost", 2.5))
    lip_l = float(cfg.get("lip_l_drop", -3.5))
    blush_a = float(cfg.get("blush_a_boost", 4.8))

    kern = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25))
    cached_pts = None
    cached_pmask = None
    f_idx = 0

    def poly_mask(pts, idxs, blur_k=15):
        m = np.zeros((h, w), dtype=np.float32)
        poly = np.array([pts[i] for i in idxs], dtype=np.int32)
        cv2.fillPoly(m, [poly], 1.0)
        if blur_k > 1:
            m = cv2.GaussianBlur(m, (blur_k, blur_k), 0)
        return m

    while True:
        ok, frame = cap.read()
        if not ok:
            break

        if f_idx % 2 == 0 or cached_pmask is None:
            small_rgb = cv2.cvtColor(cv2.resize(frame, (256, 352)), cv2.COLOR_BGR2RGB)
            s_res = seg_model.process(small_rgb)
            cached_pmask = cv2.resize(s_res.segmentation_mask, (w, h))
            m_res = mesh_model.process(small_rgb)
            if m_res.multi_face_landmarks:
                lms = m_res.multi_face_landmarks[0].landmark
                cached_pts = [(int(lm.x * w), int(lm.y * h)) for lm in lms]

        out = frame.copy()
        if cfg.get("tidy_flyaway_hair", True) and cached_pmask is not None:
            core = (cached_pmask > seg_thr).astype(np.uint8) * 255
            core = cv2.morphologyEx(core, cv2.MORPH_OPEN, kern)
            core = cv2.morphologyEx(core, cv2.MORPH_CLOSE, kern)
            alpha = cv2.GaussianBlur(core.astype(np.float32) / 255.0, (21, 21), 0)[..., None]
            bg_clean = cv2.GaussianBlur(frame, (45, 45), 0)
            out = (out.astype(np.float32) * alpha + bg_clean.astype(np.float32) * (1.0 - alpha)).astype(np.uint8)

        if cached_pts is not None:
            skin_m = poly_mask(cached_pts, FACE_OVAL, 25)
            eye_m = np.clip(poly_mask(cached_pts, LEFT_EYE, 9) + poly_mask(cached_pts, RIGHT_EYE, 9), 0, 1)
            lip_out = poly_mask(cached_pts, LIPS_OUTER, 9)
            lip_in = poly_mask(cached_pts, LIPS_INNER, 7)
            lip_m = np.clip(lip_out - lip_in, 0.0, 1.0)
            cheek_m = np.clip(poly_mask(cached_pts, LEFT_CHEEK, 45) + poly_mask(cached_pts, RIGHT_CHEEK, 45), 0, 1)
            eff_skin = np.clip(skin_m - eye_m - lip_out, 0.0, 1.0)[..., None]

            smooth = cv2.bilateralFilter(out, 9, 42, 42)
            out = (out.astype(np.float32) * (1.0 - eff_skin * skin_smooth) + smooth.astype(np.float32) * (eff_skin * skin_smooth)).astype(np.uint8)

            lab = cv2.cvtColor(out, cv2.COLOR_BGR2LAB).astype(np.float32)
            lab[:, :, 0] = np.clip(lab[:, :, 0] + lip_l * lip_m + 2.2 * eff_skin[:, :, 0], 0, 255)
            lab[:, :, 1] = np.clip(lab[:, :, 1] + lip_a * lip_m + blush_a * cheek_m, 0, 255)
            lab[:, :, 2] = np.clip(lab[:, :, 2] + lip_b * lip_m + 1.5 * eff_skin[:, :, 0], 0, 255)
            out = cv2.cvtColor(lab.astype(np.uint8), cv2.COLOR_LAB2BGR)

        writer.write(out)
        f_idx += 1

    cap.release()
    writer.release()
    seg_model.close()
    mesh_model.close()

    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(tmp_avi),
            "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-preset", "fast", "-crf", "16",
            str(out_video), "-loglevel", "error",
        ],
        check=True,
    )
    if tmp_avi.exists():
        tmp_avi.unlink()


def process_aroll(raw_video: Path, keep_segments: list[dict], filter_preset: str, media_dir: Path) -> dict:
    cfg = load_filter_preset(filter_preset)
    stitched_vid, voice_clean = stitch_and_denoise(raw_video, keep_segments, media_dir)
    out_video = media_dir / "aroll_processed.mp4"

    if cfg.get("engine") == "mediapipe_makeup":
        apply_mediapipe_makeup_seq(stitched_vid, cfg, out_video)
    else:
        apply_ffmpeg_lut_filter(stitched_vid, cfg, out_video)

    return {
        "video": str(out_video),
        "voice": str(voice_clean),
        "filter_applied": cfg.get("id", filter_preset),
        "engine": cfg.get("engine", "ffmpeg_lut"),
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Process speaker A-roll from storyboard.json.")
    ap.add_argument("--storyboard", required=True)
    ap.add_argument("--filter-override", default="")
    args = ap.parse_args()

    sb_path = Path(args.storyboard).resolve()
    sb = json.loads(sb_path.read_text(encoding="utf-8"))
    raw_vid = Path(sb["meta"]["raw_video"])
    preset = args.filter_override or sb["meta"].get("filter_preset", "01_Moc_Sang_Am_Nhanh")
    media_dir = sb_path.parent / "media"

    res = process_aroll(raw_vid, sb["keep_segments"], preset, media_dir)
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
