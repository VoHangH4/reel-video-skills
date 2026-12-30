#!/usr/bin/env python3
"""Cut the speaker out of a video frame (or photo) into a head-and-shoulders sticker PNG.

  python3 engine/face_sticker.py input.mp4 out_dir 2.0 12.3 46.5   # head-only stickers: head_<t>.png
  python3 engine/face_sticker.py input.mp4 out_dir 12.3 --bust      # head + shoulders + hands: bust_<t>.png
  python3 engine/face_sticker.py photo.jpg out_dir                  # from a photo

Pick timestamps where the face is expressive (smile, wink, surprised): extract a few frames
first and look at them. Output: out_dir/face_<t>.png (transparent background, no border;
the renderer adds the white sticker border). Uses rembg (person segmentation, model
downloaded once from GitHub) + an OpenCV face detector for the crop. If either is
unavailable it falls back to a round crop around the face/centre, which still reads as a sticker.
"""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def pip(*pk):
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--break-system-packages", *pk], check=False)


def grab(src, t, path):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", src, "-frames:v", "1", path], check=True)
    return Image.open(path).convert("RGB")


def detect_face(rgb):
    try:
        import cv2
        if not hasattr(cv2, "data"):
            raise ImportError
    except ImportError:
        pip("opencv-python-headless<5")
        try:
            import cv2
        except ImportError:
            return None
    xml = os.path.join(cv2.data.haarcascades, "haarcascade_frontalface_default.xml")
    if not os.path.exists(xml):
        return None
    g = cv2.cvtColor(np.array(rgb), cv2.COLOR_RGB2GRAY)
    m = min(rgb.size) // 8
    f = cv2.CascadeClassifier(xml).detectMultiScale(g, 1.1, 6, minSize=(m, m))
    if len(f) == 0:
        return None
    return max(f, key=lambda r: r[2] * r[3])


def segment(rgb):
    try:
        from rembg import remove, new_session
    except ImportError:
        pip("rembg[cpu]")
        try:
            from rembg import remove, new_session
        except ImportError:
            return None
    try:
        return remove(rgb, session=new_session("u2net_human_seg"))
    except Exception as e:  # model download blocked, etc.
        print("segmentation unavailable:", e)
        return None


def fill_holes(alpha):
    """Close holes inside the person mask (e.g. a mic cut out of the hand)."""
    a = np.array(alpha) > 128
    try:
        from scipy.ndimage import binary_fill_holes, binary_closing
        a = binary_closing(a, iterations=6)
        a = binary_fill_holes(a)
    except ImportError:
        pass
    m = Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5))
    return m


def make(rgb, out, mode="head"):
    W, H = rgb.size
    face = detect_face(rgb)
    if face is not None:
        x, y, w, h = face
    else:
        w = h = int(W * 0.35); x = (W - w) // 2; y = int(H * 0.25)
    if mode == "head":  # big-head sticker: hair to chin, like a cut-out photo head
        box = (int(x + w / 2 - 0.85 * w), int(y - 0.62 * h), int(x + w / 2 + 0.85 * w), int(y + h * 1.12))
    else:  # bust: head and shoulders, hands
        box = (int(x + w / 2 - 1.3 * w), int(y - 0.8 * h), int(x + w / 2 + 1.3 * w), int(y + h * 1.9))
    box = (max(0, box[0]), max(0, box[1]), min(W, box[2]), min(H, box[3]))
    cut = segment(rgb)
    if cut is not None:
        img = rgb.convert("RGBA")
        alpha = fill_holes(cut.getchannel("A"))
        if mode == "head":  # keep only an egg shape around the head: drops hands, mic, shoulders
            egg = Image.new("L", rgb.size, 0)
            cx, cy = x + w / 2, y + h * 0.38
            ImageDraw.Draw(egg).ellipse([cx - 0.8 * w, cy - 1.05 * h, cx + 0.8 * w, cy + 1.0 * h], fill=255)
            egg = egg.filter(ImageFilter.GaussianBlur(4))
            alpha = Image.fromarray((np.array(alpha, dtype=np.float32) * np.array(egg, dtype=np.float32) / 255)
                                    .astype(np.uint8))
        img.putalpha(alpha)
        img = img.crop(box)
        # soften the straight bottom edge so it reads like a bust sticker
        a = np.array(img.getchannel("A")).astype(np.float32)
        fade = int(img.height * (0.07 if mode == "head" else 0.06))
        a[-fade:] *= np.linspace(1, 0, fade)[:, None]
        img.putalpha(Image.fromarray(a.astype(np.uint8)))
    else:  # round sticker fallback
        cx, cy, r = x + w / 2, y + h / 2, int(max(w, h) * 0.95)
        img = rgb.convert("RGBA").crop((int(cx - r), int(cy - r), int(cx + r), int(cy + r)))
        m = Image.new("L", img.size, 0)
        ImageDraw.Draw(m).ellipse([0, 0, img.width - 1, img.height - 1], fill=255)
        img.putalpha(m)
    bb = img.getchannel("A").getbbox()
    if bb:
        img = img.crop(bb)
    img.save(out)
    print("saved", out, img.size)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    mode = "bust" if "--bust" in sys.argv else "head"
    src, out_dir = args[0], args[1]
    os.makedirs(out_dir, exist_ok=True)
    times = args[2:]
    pre = "head" if mode == "head" else "bust"
    if not times:
        make(Image.open(src).convert("RGB"), os.path.join(out_dir, f"{pre}.png"), mode)
        return
    for t in times:
        fr = grab(src, t, os.path.join(out_dir, f"_frame_{t}.png"))
        make(fr, os.path.join(out_dir, f"{pre}_{t}.png"), mode)


if __name__ == "__main__":
    main()
