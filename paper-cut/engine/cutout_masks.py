#!/usr/bin/env python3
"""Person masks for every frame of a clip (for the paper-cut layout: the speaker cut out of the frame).

  python3 engine/cutout_masks.py clip.mp4 masks.npy [--size 540]

Writes a uint8 array (frames x H x W) at a reduced width (default 540; enough for a smooth edge once
blurred and scaled up). Uses rembg u2net_human_seg (~0.5-1 s per frame on CPU: a 20 s clip at 30 fps takes
5-10 minutes, so start it early, in the background). Holes inside the person (a hand-held mic) are filled.
"""
import subprocess, sys, time
import numpy as np
from PIL import Image


def main():
    src, out = sys.argv[1], sys.argv[2]
    w = int(sys.argv[sys.argv.index("--size") + 1]) if "--size" in sys.argv else 540
    try:
        from scipy.ndimage import binary_fill_holes, binary_closing
    except ImportError:
        binary_fill_holes = binary_closing = None
    try:
        from rembg import remove, new_session
        sess = new_session("u2net_human_seg")
    except Exception as e:  # no rembg / model download blocked -> photo-card fallback (rounded rectangle)
        print("! person segmentation unavailable (" + str(e)[:80] + "): using a rounded photo-card cut instead")
        sess = None
    vw, vh = [int(x) for x in subprocess.check_output(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0",
         src]).decode().strip().split(",")]
    h = int(round(vh * w / vw / 2) * 2)
    rd = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-vf", f"scale={w}:{h}", "-f", "rawvideo", "-pix_fmt",
                           "rgb24", "-"], stdout=subprocess.PIPE)
    masks, st = [], time.time()
    while True:
        buf = rd.stdout.read(w * h * 3)
        if len(buf) < w * h * 3:
            break
        im = Image.frombytes("RGB", (w, h), buf)
        if sess is None:
            from PIL import ImageDraw
            card = Image.new("L", (w, h), 0)
            ImageDraw.Draw(card).rounded_rectangle([int(w * .08), int(h * .12), int(w * .92), h - 1], radius=int(w * .08),
                                                   fill=255)
            masks.append(np.array(card))
            continue
        m = np.array(remove(im, session=sess, only_mask=True))
        if binary_fill_holes is not None:
            b = binary_fill_holes(binary_closing(m > 128, iterations=3))
            m = np.where(b, np.maximum(m, 200), m).astype(np.uint8)
        masks.append(m)
        if len(masks) % 30 == 0:
            print(f"{len(masks)} frames  {time.time() - st:.0f}s", flush=True)
    np.save(out, np.stack(masks))
    print("done", out, len(masks), "frames", f"{time.time() - st:.0f}s")


if __name__ == "__main__":
    main()
