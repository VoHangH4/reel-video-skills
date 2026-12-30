"""Core helpers: palette, easing, fonts, text, sticker effects, transforms."""
import json, math, os
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_DIR = os.path.join(ROOT, "fonts")
SS = 2  # supersampling factor for sprite drawing


# ---------------------------------------------------------------- palette
def load_palette(name_or_path):
    p = name_or_path
    if not os.path.exists(p):
        p = os.path.join(ROOT, "styles", f"{name_or_path}.json")
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def hex2rgba(h, a=255):
    if isinstance(h, (tuple, list)):
        return tuple(h) if len(h) == 4 else (*h, a)
    h = h.lstrip("#")
    if len(h) == 8:
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4, 6))
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def col(pal, key, a=255):
    """Palette key or raw hex -> RGBA tuple."""
    if isinstance(key, str) and key in pal:
        return hex2rgba(pal[key], a)
    return hex2rgba(key, a)


# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def lerp(a, b, t):
    return a + (b - a) * t


def ease_out_cubic(t):
    return 1 - (1 - t) ** 3


def ease_in_cubic(t):
    return t ** 3


def ease_in_out(t):
    return 4 * t ** 3 if t < .5 else 1 - (-2 * t + 2) ** 3 / 2


def ease_out_back(t, s=1.9):
    t -= 1
    return 1 + (s + 1) * t ** 3 + s * t ** 2


def ease_out_elastic(t):
    if t <= 0 or t >= 1:
        return clamp(t)
    return 2 ** (-10 * t) * math.sin((t * 10 - .75) * (2 * math.pi) / 3) + 1


def ease_out_bounce(t):
    n, d = 7.5625, 2.75
    if t < 1 / d:
        return n * t * t
    if t < 2 / d:
        t -= 1.5 / d; return n * t * t + .75
    if t < 2.5 / d:
        t -= 2.25 / d; return n * t * t + .9375
    t -= 2.625 / d; return n * t * t + .984375


# ---------------------------------------------------------------- fonts / text
FONTS = {
    "display": ("Baloo2.ttf", b"ExtraBold"),
    "display-bold": ("Baloo2.ttf", b"Bold"),
    "heavy": ("BeVietnamPro-ExtraBold.ttf", None),
    "bold": ("BeVietnamPro-Bold.ttf", None),
    "body": ("BeVietnamPro-Medium.ttf", None),
}


@lru_cache(maxsize=128)
def font(kind, size):
    fn, var = FONTS.get(kind, FONTS["body"])
    f = ImageFont.truetype(os.path.join(FONT_DIR, fn), int(size))
    if var:
        try:
            f.set_variation_by_name(var)
        except Exception:
            pass
    return f


def text_w(f, s):
    return f.getlength(s)


def wrap(text, f, max_w):
    lines = []
    for para in str(text).split("\n"):
        words, cur = para.split(" "), ""
        for w in words:
            t = (cur + " " + w).strip()
            if text_w(f, t) <= max_w or not cur:
                cur = t
            else:
                lines.append(cur); cur = w
        lines.append(cur)
    return lines


def line_h(f):
    a, d = f.getmetrics()
    return a + d


# ---------------------------------------------------------------- sticker fx
def canvas(w, h):
    return Image.new("RGBA", (int(w), int(h)), (0, 0, 0, 0))


def finish(img):
    """Downscale a supersampled sprite to final size (antialias)."""
    if SS == 1:
        return img
    return img.resize((max(1, img.width // SS), max(1, img.height // SS)), Image.LANCZOS)


def outline(img, width, color=(255, 255, 255, 255)):
    """White die-cut sticker border around alpha shape."""
    if width <= 0:
        return img
    pad = width + 2
    big = canvas(img.width + pad * 2, img.height + pad * 2)
    big.alpha_composite(img, (pad, pad))
    a = big.getchannel("A").point(lambda v: 255 if v > 20 else 0)
    k = width * 2 + 1
    grown = a
    # MaxFilter needs odd sizes <= ~ big; grow iteratively for round corners
    step = 5
    remaining = width
    while remaining > 0:
        s = min(step, remaining)
        grown = grown.filter(ImageFilter.MaxFilter(s * 2 + 1 if s * 2 + 1 <= 11 else 11))
        remaining -= s
    grown = grown.filter(ImageFilter.GaussianBlur(1.2)).point(lambda v: 255 if v > 110 else 0)
    border = Image.new("RGBA", big.size, color)
    border.putalpha(grown)
    border.alpha_composite(big)
    return border


def shadow(img, offset=(0, 10), blur=12, alpha=60):
    pad = blur * 2 + max(abs(offset[0]), abs(offset[1]))
    out = canvas(img.width + pad * 2, img.height + pad * 2)
    a = img.getchannel("A").point(lambda v: v * alpha // 255)
    sh = Image.new("RGBA", img.size, (60, 30, 50, 255))
    sh.putalpha(a)
    tmp = canvas(*out.size)
    tmp.alpha_composite(sh, (pad + offset[0], pad + offset[1]))
    tmp = tmp.filter(ImageFilter.GaussianBlur(blur))
    tmp.alpha_composite(img, (pad, pad))
    return tmp


def stickerize(img, border=None, drop=True):
    """img is final-resolution RGBA. Add white border + soft drop shadow."""
    if border is None:
        border = max(6, int(min(img.size) * 0.035))
    out = outline(img, border) if border else img
    if drop:
        out = shadow(out, (0, max(6, border)), blur=max(8, border * 2), alpha=55)
    return out


def rrect(d, box, r, fill=None, outline_c=None, width=0):
    d.rounded_rectangle([int(v) for v in box], radius=int(r), fill=fill, outline=outline_c, width=int(width))


# ---------------------------------------------------------------- transforms
def transform(sprite, scale=1.0, rot=0.0, alpha=1.0, sx=1.0, sy=1.0):
    if sprite is None:
        return None
    img = sprite
    fx, fy = scale * sx, scale * sy
    if fx <= 0.01 or fy <= 0.01 or alpha <= 0.01:
        return None
    if abs(fx - 1) > 1e-3 or abs(fy - 1) > 1e-3:
        img = img.resize((max(1, int(img.width * fx)), max(1, int(img.height * fy))), Image.BICUBIC)
    if abs(rot) > 0.05:
        img = img.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 0.999:
        a = img.getchannel("A").point(lambda v: int(v * alpha))
        img = img.copy(); img.putalpha(a)
    return img


def paste_center(frame, img, cx, cy):
    if img is None:
        return
    x, y = int(round(cx - img.width / 2)), int(round(cy - img.height / 2))
    # clip
    if x >= frame.width or y >= frame.height or x + img.width <= 0 or y + img.height <= 0:
        return
    sx, sy = max(0, -x), max(0, -y)
    crop = img.crop((sx, sy, min(img.width, frame.width - x), min(img.height, frame.height - y)))
    frame.alpha_composite(crop, (x + sx, y + sy))
