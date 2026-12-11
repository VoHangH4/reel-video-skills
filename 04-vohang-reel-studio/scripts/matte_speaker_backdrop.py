#!/usr/bin/env python3
"""Reusable portrait matting CLI for Vo Hang Reel Studio (Hybrid Maz v2).
Removes busy room background from vertical talking-head video using MediaPipe SelfieSegmentation
(largest-connected-component filter + temporal EMA smoothing with jump-cut reset)
and composites cleanly onto a real interior photo backdrop (default: sunlit window + pothos).
"""
import argparse
import os
import subprocess
import time
import cv2
import numpy as np
import mediapipe as mp


def prepare_bg(bg_path: str, w: int, h: int, top_crop_ratio: float = 0.70, blur_ksize: int = 15, blur_sigma: float = 3.2) -> np.ndarray:
    bg = cv2.imread(bg_path)
    if bg is None:
        raise RuntimeError(f"Cannot read backdrop image: {bg_path}")
    bh, bw = bg.shape[:2]
    crop = bg[0 : max(1, int(bh * top_crop_ratio)), :]
    sc = max(w / crop.shape[1], h / crop.shape[0])
    rs = cv2.resize(crop, (int(round(crop.shape[1] * sc)), int(round(crop.shape[0] * sc))), interpolation=cv2.INTER_LANCZOS4)
    x0 = (rs.shape[1] - w) // 2
    y0 = (rs.shape[0] - h) // 2
    fit = rs[y0 : y0 + h, x0 : x0 + w]
    if blur_ksize >= 3 and blur_ksize % 2 == 1:
        fit = cv2.GaussianBlur(fit, (blur_ksize, blur_ksize), blur_sigma)
    return fit.astype(np.float32)


def polish_fg(bgr: np.ndarray) -> np.ndarray:
    f = bgr.astype(np.float32)
    f[:, :, 2] = np.clip(f[:, :, 2] * 1.030 + 2.0, 0, 255)
    f[:, :, 1] = np.clip(f[:, :, 1] * 1.020 + 2.0, 0, 255)
    f[:, :, 0] = np.clip(f[:, :, 0] * 0.995 + 1.0, 0, 255)
    return f


def keep_largest_component(alpha_small: np.ndarray, k_dilate: np.ndarray) -> np.ndarray:
    bin_mask = (alpha_small > 0.38).astype(np.uint8)
    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(bin_mask, connectivity=8)
    if num_labels <= 1:
        return alpha_small
    largest_lbl = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    keep = (labels == largest_lbl).astype(np.float32)
    keep = cv2.dilate(keep, k_dilate, iterations=2)
    keep = cv2.GaussianBlur(keep, (7, 7), 1.5)
    return alpha_small * keep


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True, help="Cut talking-head MP4 (vertical 9:16)")
    ap.add_argument("--audio", required=True, help="Cleaned 48kHz WAV voiceover")
    ap.add_argument("--bg", required=True, help="Real backdrop photo path")
    ap.add_argument("--out", required=True, help="Output matted MP4 path")
    ap.add_argument("--top-crop", type=float, default=0.70, help="Upper fraction of backdrop to keep (default 0.70)")
    args = ap.parse_args()

    t0 = time.time()
    cap = cv2.VideoCapture(args.video)
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open video: {args.video}")

    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    sw, sh = w // 2, h // 2
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    print(f"Matting {w}x{h} (seg @{sw}x{sh}) @ {fps:.2f}fps, ~{total} frames", flush=True)

    bg = prepare_bg(args.bg, w, h, top_crop_ratio=args.top_crop)
    k_close = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    k_erode = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    k_dilate = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    ffmpeg_cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{w}x{h}", "-pix_fmt", "bgr24", "-r", f"{fps:.6f}",
        "-i", "-",
        "-i", args.audio,
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-shortest", "-movflags", "+faststart",
        args.out,
    ]
    proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE)

    prev_alpha = None
    idx = 0
    with mp.solutions.selfie_segmentation.SelfieSegmentation(model_selection=1) as seg:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            small_rgb = cv2.cvtColor(cv2.resize(frame, (sw, sh), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB)
            raw = seg.process(small_rgb).segmentation_mask
            alpha_s = np.clip((raw - 0.30) / (0.85 - 0.30), 0.0, 1.0)
            alpha_s = keep_largest_component(alpha_s, k_dilate)
            alpha_s = cv2.erode(alpha_s, k_erode, iterations=1)
            alpha_s = cv2.morphologyEx(alpha_s, cv2.MORPH_CLOSE, k_close)
            alpha_s = cv2.GaussianBlur(alpha_s, (5, 5), 1.1)
            if prev_alpha is not None and float(np.mean(np.abs(alpha_s - prev_alpha))) < 0.065:
                alpha_s = 0.74 * alpha_s + 0.26 * prev_alpha
            prev_alpha = alpha_s
            alpha = cv2.resize(alpha_s, (w, h), interpolation=cv2.INTER_LINEAR)[:, :, None]
            fg = polish_fg(frame)
            comp = (fg * alpha + bg * (1.0 - alpha)).astype(np.uint8)
            proc.stdin.write(comp.tobytes())
            idx += 1
            if idx % 600 == 0:
                print(f"Processed {idx}/{total} frames ({time.time() - t0:.1f}s)", flush=True)

    cap.release()
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError("FFmpeg encoding failed")
    print(f"DONE: {idx} frames in {time.time() - t0:.1f}s -> {args.out}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
