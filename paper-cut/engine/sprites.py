"""Procedural sticker sprites. Every builder returns a final-resolution RGBA image.
All drawing happens at SS x size, then finish() downsamples for clean edges.
Nothing here copies an existing character or brand: shapes are generic and original."""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from core import (SS, canvas, finish, stickerize, rrect, col, font, wrap, line_h, text_w, hex2rgba)


def _lighten(c, k=0.35):
    return tuple(int(v + (255 - v) * k) for v in c[:3]) + (c[3] if len(c) > 3 else 255,)


def _darken(c, k=0.2):
    return tuple(int(v * (1 - k)) for v in c[:3]) + (c[3] if len(c) > 3 else 255,)


# ================================================================ background
def background(pal, W, H, kind="stripes", band=None, band_y=0.5, band_h=0.22, seed=3):
    paper = col(pal, "paper")
    img = Image.new("RGBA", (W, H), paper)
    d = ImageDraw.Draw(img)
    band_c = col(pal, band or "primary")
    if kind == "stripes":
        y0 = int(H * band_y - H * band_h / 2); y1 = int(H * band_y + H * band_h / 2)
        d.rectangle([0, y0, W, y1], fill=band_c)
        dark = _darken(band_c, .12)
        for k in range(3):  # pinstripes above / below band
            o = 22 + k * 16
            d.rectangle([0, y0 - o, W, y0 - o + 5], fill=band_c)
            d.rectangle([0, y1 + o - 5, W, y1 + o], fill=band_c)
        d.rectangle([0, y1 - 10, W, y1], fill=dark)
    elif kind == "grid":
        g = _darken(paper, .07)
        for x in range(0, W, 60):
            d.line([x, 0, x, H], fill=g, width=2)
        for y in range(0, H, 60):
            d.line([0, y, W, y], fill=g, width=2)
    elif kind == "dots":
        g = _lighten(band_c, .35)
        for y in range(30, H, 90):
            for x in range(30 + (45 if (y // 90) % 2 else 0), W, 90):
                d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=g)
    elif kind == "split":
        d.rectangle([0, 0, W, int(H * band_y)], fill=band_c)
        d.rectangle([0, int(H * band_y), W, H], fill=col(pal, "secondary"))
    elif kind == "kraft":  # brown craft paper, a strip of washi tape colour along the bottom
        img = Image.new("RGBA", (W, H), hex2rgba("#D9B98C"))
        d = ImageDraw.Draw(img)
        rng0 = np.random.default_rng(seed + 11)
        for _ in range(900):
            x = int(rng0.integers(0, W)); y = int(rng0.integers(0, H)); ln = int(rng0.integers(20, 90))
            c0 = int(rng0.integers(-25, 15))
            d.line([(x, y), (x + ln, y + int(rng0.integers(-3, 4)))], fill=(0xD9 + c0, 0xB9 + c0, 0x8C + c0, 255), width=2)
        if band:
            y0 = int(H * band_y)
            d.rectangle([0, y0, W, y0 + int(H * band_h)], fill=band_c)
    elif kind == "ruled":  # notepad: thick ink rules on cream, like a printed worksheet
        inkc = col(pal, "ink")
        y = int(H * band_y)
        while y < H:
            d.rectangle([0, y, W, y + 7], fill=inkc)
            y += 74
        d.rectangle([0, int(H * band_y) - 70, W, int(H * band_y) - 40], fill=band_c)
    elif kind == "lined":
        g = _lighten(band_c, .2)
        for y in range(120, H, 70):
            d.line([0, y, W, y], fill=g, width=3)
        d.line([110, 0, 110, H], fill=col(pal, "accent", 120), width=3)
    # paper grain
    rng = np.random.default_rng(seed)
    n = rng.normal(0, 6, (H, W)).astype(np.int16)
    arr = np.array(img).astype(np.int16)
    arr[..., :3] = np.clip(arr[..., :3] + n[..., None], 0, 255)
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


# ================================================================ text sprites
def title(pal, text, size=120, color="accent", stroke="white", max_w=900, kind="display", stroke_w=None):
    f = font(kind, size * SS)
    lines = wrap(text, f, max_w * SS)
    lh = int(line_h(f) * 0.86)
    sw = (stroke_w or max(6, size // 9)) * SS
    w = int(max(text_w(f, l) for l in lines)) + sw * 2 + 20 * SS
    h = lh * len(lines) + sw * 2 + 30 * SS
    img = canvas(w, h)
    d = ImageDraw.Draw(img)
    y = sw + 6 * SS
    for l in lines:
        lw = text_w(f, l)
        x = (w - lw) / 2
        d.text((x, y), l, font=f, fill=col(pal, color), stroke_width=sw, stroke_fill=col(pal, stroke))
        y += lh
    img = finish(img)
    from core import shadow
    return shadow(img, (0, 8), 6, 70)


def caption(pal, text, size=40, max_w=820, bg="white", fg="ink"):
    f = font("bold", size * SS)
    lines = wrap(text, f, max_w * SS)
    lh = int(line_h(f) * 1.05)
    px, py = 34 * SS, 20 * SS
    w = int(max(text_w(f, l) for l in lines)) + px * 2
    h = lh * len(lines) + py * 2
    img = canvas(w, h)
    d = ImageDraw.Draw(img)
    rrect(d, (0, 0, w - 1, h - 1), 18 * SS, fill=col(pal, bg))
    y = py
    for l in lines:
        d.text(((w - text_w(f, l)) / 2, y), l, font=f, fill=col(pal, fg))
        y += lh
    from core import shadow
    return shadow(finish(img), (0, 6), 8, 45)


def bubble(pal, text, size=40, max_w=560, fill="white", fg="ink", tail="left"):
    f = font("bold", size * SS)
    lines = wrap(text, f, max_w * SS)
    lh = int(line_h(f) * 1.05)
    px, py = 36 * SS, 24 * SS
    w = int(max(text_w(f, l) for l in lines)) + px * 2
    bh = lh * len(lines) + py * 2
    th = 40 * SS
    img = canvas(w, bh + th)
    d = ImageDraw.Draw(img)
    rrect(d, (0, 0, w - 1, bh), 40 * SS, fill=col(pal, fill))
    tx = w * (0.22 if tail == "left" else 0.78)
    d.polygon([(tx - 26 * SS, bh - 4), (tx + 26 * SS, bh - 4), (tx + (-30 if tail == "left" else 30) * SS, bh + th)],
              fill=col(pal, fill))
    y = py
    for l in lines:
        d.text(((w - text_w(f, l)) / 2, y), l, font=f, fill=col(pal, fg))
        y += lh
    return stickerize(finish(img), border=0)


# ================================================================ shapes
def shape(pal, kind="heart", size=120, color="accent"):
    S = size * SS
    img = canvas(S, S)
    d = ImageDraw.Draw(img)
    c = col(pal, color)
    if kind == "heart":
        r = S * 0.27
        d.ellipse([S * .1, S * .15, S * .1 + 2 * r, S * .15 + 2 * r], fill=c)
        d.ellipse([S * .9 - 2 * r, S * .15, S * .9, S * .15 + 2 * r], fill=c)
        d.polygon([(S * .12, S * .38), (S * .88, S * .38), (S * .5, S * .9)], fill=c)
    elif kind in ("star", "sparkle"):
        pts = []
        n, inner = (5, .45) if kind == "star" else (4, .22)
        for i in range(n * 2):
            a = -math.pi / 2 + i * math.pi / n
            r = S * .48 * (1 if i % 2 == 0 else inner)
            pts.append((S / 2 + r * math.cos(a), S / 2 + r * math.sin(a)))
        d.polygon(pts, fill=c)
    elif kind == "cloud":
        for (x, y, r) in [(.3, .58, .2), (.5, .45, .26), (.72, .58, .2), (.5, .62, .22)]:
            d.ellipse([S * (x - r), S * (y - r), S * (x + r), S * (y + r)], fill=c)
    elif kind == "flower":
        for i in range(6):
            a = i * math.pi / 3
            x, y = S / 2 + S * .22 * math.cos(a), S / 2 + S * .22 * math.sin(a)
            d.ellipse([x - S * .18, y - S * .18, x + S * .18, y + S * .18], fill=c)
        d.ellipse([S * .36, S * .36, S * .64, S * .64], fill=col(pal, "cream"))
    else:  # dot
        d.ellipse([S * .1, S * .1, S * .9, S * .9], fill=c)
    return stickerize(finish(img), border=max(5, size // 14))


# ================================================================ icons (drawn into existing draw ctx)
def icon(d, kind, cx, cy, s, c, bg):
    if kind == "mic":
        rrect(d, (cx - s * .14, cy - s * .42, cx + s * .14, cy + s * .08), s * .14, fill=c)
        d.arc([cx - s * .26, cy - s * .2, cx + s * .26, cy + s * .2], 0, 180, fill=c, width=int(s * .06))
        d.line([(cx, cy + s * .2), (cx, cy + s * .38)], fill=c, width=int(s * .06))
        d.line([(cx - s * .15, cy + s * .38), (cx + s * .15, cy + s * .38)], fill=c, width=int(s * .06))
    elif kind == "camera":
        rrect(d, (cx - s * .44, cy - s * .26, cx + s * .2, cy + s * .26), s * .08, fill=c)
        d.polygon([(cx + s * .22, cy), (cx + s * .44, cy - s * .2), (cx + s * .44, cy + s * .2)], fill=c)
    elif kind == "book":
        d.polygon([(cx, cy - s * .25), (cx - s * .44, cy - s * .35), (cx - s * .44, cy + s * .3), (cx, cy + s * .38)], fill=c)
        d.polygon([(cx + s * .03, cy - s * .25), (cx + s * .44, cy - s * .35), (cx + s * .44, cy + s * .3), (cx + s * .03, cy + s * .38)], fill=c)
    elif kind == "trophy":
        d.pieslice([cx - s * .3, cy - s * .55, cx + s * .3, cy + s * .1], 0, 180, fill=c)
        d.rectangle([cx - s * .3, cy - s * .38, cx + s * .3, cy - s * .22], fill=c)
        d.rectangle([cx - s * .05, cy + s * .08, cx + s * .05, cy + s * .25], fill=c)
        rrect(d, (cx - s * .22, cy + s * .24, cx + s * .22, cy + s * .36), s * .04, fill=c)
        for sgn in (-1, 1):
            d.arc([cx + sgn * s * .3 - s * .14, cy - s * .36, cx + sgn * s * .3 + s * .14, cy - s * .08],
                  -90 if sgn > 0 else 90, 90 if sgn > 0 else 270, fill=c, width=int(s * .05))
    elif kind == "play":
        d.polygon([(cx - s * .3, cy - s * .38), (cx - s * .3, cy + s * .38), (cx + s * .38, cy)], fill=c)
    elif kind == "image":
        rrect(d, (cx - s * .45, cy - s * .38, cx + s * .45, cy + s * .38), s * .08, outline_c=c, width=s * .08)
        d.polygon([(cx - s * .35, cy + s * .28), (cx - s * .05, cy - s * .08), (cx + s * .15, cy + s * .14),
                   (cx + s * .25, cy + s * .02), (cx + s * .38, cy + s * .28)], fill=c)
        d.ellipse([cx + s * .1, cy - s * .28, cx + s * .26, cy - s * .12], fill=c)
    elif kind == "carousel":
        for k, o in enumerate((-.22, 0, .22)):
            x = cx + s * o
            rrect(d, (x - s * .2, cy - s * .32, x + s * .2, cy + s * .32), s * .06, fill=bg if k < 2 else c,
                  outline_c=c, width=s * .07)
    elif kind == "heart":
        r = s * .2
        d.ellipse([cx - s * .4, cy - s * .3, cx - s * .4 + 2 * r, cy - s * .3 + 2 * r], fill=c)
        d.ellipse([cx + s * .4 - 2 * r, cy - s * .3, cx + s * .4, cy - s * .3 + 2 * r], fill=c)
        d.polygon([(cx - s * .38, cy - s * .08), (cx + s * .38, cy - s * .08), (cx, cy + s * .38)], fill=c)
    elif kind == "chat":
        rrect(d, (cx - s * .42, cy - s * .32, cx + s * .42, cy + s * .2), s * .14, fill=c)
        d.polygon([(cx - s * .2, cy + s * .15), (cx - s * .3, cy + s * .4), (cx + s * .02, cy + s * .18)], fill=c)
    elif kind == "chart":
        for k, hh in enumerate((.3, .5, .75)):
            x = cx - s * .32 + k * s * .26
            rrect(d, (x, cy + s * .38 - s * hh, x + s * .18, cy + s * .38), s * .04, fill=c)
    elif kind == "calendar":
        rrect(d, (cx - s * .4, cy - s * .32, cx + s * .4, cy + s * .38), s * .08, outline_c=c, width=s * .08)
        d.rectangle([cx - s * .4, cy - s * .32, cx + s * .4, cy - s * .12], fill=c)
        for i in range(3):
            for j in range(2):
                x, y = cx - s * .24 + i * s * .24, cy + j * s * .18
                d.ellipse([x - s * .05, y - s * .05, x + s * .05, y + s * .05], fill=c)
    elif kind == "check":
        d.line([(cx - s * .32, cy), (cx - s * .08, cy + s * .25), (cx + s * .35, cy - s * .28)], fill=c,
               width=int(s * .14), joint="curve")
    elif kind == "star":
        pts = [(cx + s * .42 * (1 if i % 2 == 0 else .45) * math.cos(-math.pi / 2 + i * math.pi / 5),
                cy + s * .42 * (1 if i % 2 == 0 else .45) * math.sin(-math.pi / 2 + i * math.pi / 5)) for i in range(10)]
        d.polygon(pts, fill=c)
    elif kind == "bulb":
        d.ellipse([cx - s * .3, cy - s * .42, cx + s * .3, cy + s * .18], fill=c)
        rrect(d, (cx - s * .15, cy + s * .12, cx + s * .15, cy + s * .38), s * .05, fill=c)


# ================================================================ card
def card(pal, label="REEL", icon_kind="play", w=300, h=380, color="secondary", label_size=None):
    W, H = w * SS, h * SS
    img = canvas(W, H)
    d = ImageDraw.Draw(img)
    c = col(pal, color)
    rrect(d, (0, 0, W - 1, H - 1), 36 * SS, fill=col(pal, "white"))
    rrect(d, (16 * SS, 16 * SS, W - 16 * SS, H * .7), 26 * SS, fill=c)
    icon(d, icon_kind, W / 2, H * .38, min(W, H) * .42, col(pal, "white"), c)
    ls = label_size or int(h * .13)
    f = font("display", ls * SS)
    while text_w(f, label) > W * .88 and ls > 14:
        ls -= 2; f = font("display", ls * SS)
    tw = text_w(f, label)
    d.text(((W - tw) / 2, H * .72), label, font=f, fill=col(pal, "ink"))
    return stickerize(finish(img), border=10)


# ================================================================ sign / note
def sign(pal, text, w=640, size=70, color="cream", ink="ink", tape="secondary"):
    f = font("display", size * SS)
    lines = wrap(text, f, (w - 80) * SS)
    lh = int(line_h(f) * .9)
    W = w * SS
    H = lh * len(lines) + 120 * SS
    img = canvas(W, H + 40 * SS)
    d = ImageDraw.Draw(img)
    rrect(d, (0, 40 * SS, W - 1, H + 40 * SS - 1), 20 * SS, fill=col(pal, color))
    y = 40 * SS + 55 * SS
    for l in lines:
        d.text(((W - text_w(f, l)) / 2, y - 10 * SS), l, font=f, fill=col(pal, ink))
        y += lh
    # tape
    t = canvas(200 * SS, 60 * SS)
    ImageDraw.Draw(t).rectangle([0, 0, 200 * SS, 60 * SS], fill=col(pal, tape, 210))
    t = t.rotate(-6, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(t, (int(W / 2 - t.width / 2), 10 * SS))
    return stickerize(finish(img), border=10)


# ================================================================ phone mock
def phone(pal, text="", w=360, color="primary", screen="secondary", icon_kind="play"):
    W = w * SS; H = int(w * 1.9) * SS
    img = canvas(W, H)
    d = ImageDraw.Draw(img)
    rrect(d, (0, 0, W - 1, H - 1), 60 * SS, fill=col(pal, color))
    rrect(d, (20 * SS, 20 * SS, W - 20 * SS, H - 20 * SS), 46 * SS, fill=col(pal, screen))
    rrect(d, (W * .36, 34 * SS, W * .64, 54 * SS), 10 * SS, fill=col(pal, color))
    icon(d, icon_kind, W / 2, H * .45, W * .4, col(pal, "white"), col(pal, screen))
    if text:
        f = font("display", int(w * .13) * SS)
        lines = wrap(text, f, W * .8)
        y = H * .66
        for l in lines:
            d.text(((W - text_w(f, l)) / 2, y), l, font=f, fill=col(pal, "white"),
                   stroke_width=4 * SS, stroke_fill=col(pal, "ink"))
            y += line_h(f) * .9
    return stickerize(finish(img), border=10)


# ================================================================ character
def character(pal, h=700, hair="hair", outfit="primary", glasses=True, pose="stand", hairstyle="long",
              skin="skin", expression="smile", face=None):
    """Original chibi sticker person. pose: stand | wave | cheer | point.
    face: path to a head sticker PNG (from face_sticker.py) -> photo head on a cartoon body."""
    H = h * SS; W = int(h * .9) * SS
    img = canvas(W, H)
    d = ImageDraw.Draw(img)
    cx = W / 2
    hc, oc, sc = col(pal, hair), col(pal, outfit), col(pal, skin)
    ink = col(pal, "ink")
    head_r = H * .23
    head_cy = H * .3
    # back hair
    if hairstyle == "long" and not face:
        rrect(d, (cx - head_r * 1.08, head_cy - head_r * .9, cx + head_r * 1.08, head_cy + head_r * 1.9),
              head_r * .6, fill=hc)
    elif hairstyle == "bun" and not face:
        d.ellipse([cx - head_r * .45, head_cy - head_r * 1.55, cx + head_r * .45, head_cy - head_r * .65], fill=hc)
    # body / dress
    by = head_cy + head_r * .85
    d.polygon([(cx - head_r * .55, by), (cx + head_r * .55, by), (cx + head_r * 1.05, H * .93),
               (cx - head_r * 1.05, H * .93)], fill=oc)
    rrect(d, (cx - head_r * 1.05, H * .86, cx + head_r * 1.05, H * .95), head_r * .1, fill=oc)
    d.ellipse([cx - head_r * .28, by - head_r * .05, cx + head_r * .28, by + head_r * .25], fill=sc)  # neck
    # legs
    for s in (-1, 1):
        rrect(d, (cx + s * head_r * .42 - head_r * .14, H * .93, cx + s * head_r * .42 + head_r * .14, H * .995),
              head_r * .1, fill=sc)
    # arms
    aw = head_r * .2

    def arm(x0, y0, x1, y1):
        d.line([(x0, y0), (x1, y1)], fill=sc, width=int(aw * 2))
        d.ellipse([x1 - aw * 1.2, y1 - aw * 1.2, x1 + aw * 1.2, y1 + aw * 1.2], fill=sc)

    sy = by + head_r * .35
    L = head_r * 1.15
    left = (cx - head_r * .55, sy, cx - head_r * .95, sy + L * .9)
    right = (cx + head_r * .55, sy, cx + head_r * .95, sy + L * .9)
    if pose in ("wave", "point"):
        right = (cx + head_r * .55, sy, cx + head_r * 1.35, sy - L * .65)
    if pose == "cheer":
        left = (cx - head_r * .55, sy, cx - head_r * 1.3, sy - L * .7)
        right = (cx + head_r * .55, sy, cx + head_r * 1.3, sy - L * .7)
    arm(*left); arm(*right)
    if face:
        fimg = Image.open(face).convert("RGBA")
        fw = head_r * 2.15
        fimg = fimg.resize((int(fw), int(fimg.height * fw / fimg.width)), Image.LANCZOS)
        img.alpha_composite(fimg, (int(cx - fimg.width / 2), int(by + head_r * .12 - fimg.height)))
        return stickerize(finish(img), border=max(8, h // 50))
    # head
    d.ellipse([cx - head_r, head_cy - head_r, cx + head_r, head_cy + head_r], fill=sc)
    # bangs
    if hairstyle != "short":
        d.pieslice([cx - head_r * 1.06, head_cy - head_r * 1.08, cx + head_r * 1.06, head_cy + head_r * .7],
                   180, 360, fill=hc)
        d.pieslice([cx - head_r * 1.06, head_cy - head_r * .6, cx - head_r * .1, head_cy + head_r * .2],
                   180, 300, fill=hc)
    else:
        d.pieslice([cx - head_r * 1.05, head_cy - head_r * 1.08, cx + head_r * 1.05, head_cy + head_r * .5],
                   180, 360, fill=hc)
    # face
    ey = head_cy + head_r * .18
    for s in (-1, 1):
        ex = cx + s * head_r * .38
        if expression == "happy":
            d.arc([ex - head_r * .14, ey - head_r * .12, ex + head_r * .14, ey + head_r * .12], 200, 340,
                  fill=ink, width=int(head_r * .07))
        else:
            d.ellipse([ex - head_r * .09, ey - head_r * .13, ex + head_r * .09, ey + head_r * .13], fill=ink)
            d.ellipse([ex - head_r * .02, ey - head_r * .09, ex + head_r * .05, ey - head_r * .02],
                      fill=(255, 255, 255, 255))
        d.ellipse([ex + s * head_r * .08 - head_r * .14, ey + head_r * .2, ex + s * head_r * .08 + head_r * .14,
                   ey + head_r * .34], fill=col(pal, "primary", 200))
        if glasses:
            d.ellipse([ex - head_r * .24, ey - head_r * .24, ex + head_r * .24, ey + head_r * .24],
                      outline=col(pal, "primary_dark"), width=int(head_r * .05))
    if glasses:
        d.line([(cx - head_r * .14, ey), (cx + head_r * .14, ey)], fill=col(pal, "primary_dark"),
               width=int(head_r * .05))
    my = head_cy + head_r * .52
    if expression in ("smile", "happy"):
        d.arc([cx - head_r * .16, my - head_r * .12, cx + head_r * .16, my + head_r * .1], 10, 170, fill=ink,
              width=int(head_r * .06))
    elif expression == "wow":
        d.ellipse([cx - head_r * .08, my - head_r * .06, cx + head_r * .08, my + head_r * .14], fill=ink)
    elif expression == "sad":
        d.arc([cx - head_r * .14, my, cx + head_r * .14, my + head_r * .2], 200, 340, fill=ink,
              width=int(head_r * .06))
    return stickerize(finish(img), border=max(8, h // 50))


# ================================================================ machine
class Machine:
    """Pastel retro content machine. .body is the sprite, .screen is (x0,y0,x1,y1) in sprite coords,
    .slot is (x,y) of the output slot centre in sprite coords."""

    def __init__(self, pal, w=760, title_text="content machine", color="primary", accent="secondary"):
        self.pal = pal
        W = w * SS; H = int(w * 1.6) * SS
        img = canvas(W, H)
        d = ImageDraw.Draw(img)
        c, a = col(pal, color), col(pal, accent)
        light = _lighten(c, .35)
        # antenna heart
        d.line([(W / 2, 30 * SS), (W / 2, 110 * SS)], fill=_darken(c, .15), width=10 * SS)
        hs = 70 * SS
        d.ellipse([W / 2 - hs * .55, 0, W / 2 - hs * .55 + hs * .6, hs * .6], fill=a)
        d.ellipse([W / 2 + hs * .55 - hs * .6, 0, W / 2 + hs * .55, hs * .6], fill=a)
        d.polygon([(W / 2 - hs * .52, hs * .38), (W / 2 + hs * .52, hs * .38), (W / 2, hs * .95)], fill=a)
        top = 100 * SS
        rrect(d, (0, top, W - 1, H - 1), 70 * SS, fill=c)
        rrect(d, (14 * SS, top + 14 * SS, W - 14 * SS, H - 14 * SS), 60 * SS, outline_c=light, width=6 * SS)
        # screen bezel + screen
        sb = (56 * SS, top + 60 * SS, W - 56 * SS, top + H * .45)
        rrect(d, sb, 40 * SS, fill=light)
        sc = (sb[0] + 26 * SS, sb[1] + 26 * SS, sb[2] - 26 * SS, sb[3] - 26 * SS)
        rrect(d, sc, 26 * SS, fill=col(pal, "cream"))
        # header bar
        rrect(d, (sc[0], sc[1], sc[2], sc[1] + 64 * SS), 26 * SS, fill=a)
        d.rectangle([sc[0], sc[1] + 34 * SS, sc[2], sc[1] + 64 * SS], fill=a)
        for k in range(3):
            x = sc[0] + 36 * SS + k * 34 * SS
            d.ellipse([x - 10 * SS, sc[1] + 22 * SS, x + 10 * SS, sc[1] + 42 * SS], fill=col(pal, "white"))
        f = font("display", 34 * SS)
        d.text((sc[2] - 30 * SS - text_w(f, title_text), sc[1] + 8 * SS), title_text, font=f, fill=col(pal, "white"))
        # grille dots
        gy = sb[3] + 50 * SS
        for row in range(2):
            for k in range(7):
                x = W / 2 + (k - 3) * 44 * SS
                y = gy + row * 36 * SS
                d.ellipse([x - 9 * SS, y - 9 * SS, x + 9 * SS, y + 9 * SS], fill=_darken(c, .12))
        # keyboard
        ky0 = gy + 100 * SS
        kb = (70 * SS, ky0, W - 70 * SS, ky0 + 190 * SS)
        rrect(d, kb, 34 * SS, fill=light)
        self.keys = []
        cols_n, rows_n = 9, 3
        kw = (kb[2] - kb[0] - 40 * SS) / cols_n
        kh = (kb[3] - kb[1] - 30 * SS) / rows_n
        for r in range(rows_n):
            for k in range(cols_n):
                x0 = kb[0] + 20 * SS + k * kw; y0 = kb[1] + 15 * SS + r * kh
                box = (x0 + 5 * SS, y0 + 5 * SS, x0 + kw - 5 * SS, y0 + kh - 5 * SS)
                rrect(d, box, 12 * SS, fill=col(pal, "white"))
                self.keys.append(tuple(v / SS for v in box))
        # big button
        bx, by = W / 2, kb[3] + 70 * SS
        rrect(d, (bx - 170 * SS, by - 40 * SS, bx + 170 * SS, by + 40 * SS), 40 * SS, fill=a)
        f2 = font("display", 40 * SS)
        lbl = "tạo ngay"
        d.text((bx - text_w(f2, lbl) / 2, by - 30 * SS), lbl, font=f2, fill=col(pal, "white"))
        self.button = (bx / SS, by / SS)
        # output slot
        sy = H - 90 * SS
        rrect(d, (W * .2, sy - 26 * SS, W * .8, sy + 26 * SS), 26 * SS, fill=_darken(c, .35))
        self.slot = (W / 2 / SS, sy / SS)
        self.screen = tuple(v / SS for v in (sc[0], sc[1] + 64 * SS, sc[2], sc[3]))
        raw = finish(img)
        self.border = 12
        st = stickerize(raw, border=self.border)
        # offset from raw sprite coords to stickerized coords
        self.off = ((st.width - raw.width) / 2, (st.height - raw.height) / 2 - 3)
        self.body = st
        self.raw_size = raw.size

    def screen_layer(self, lines, progress=1.0, size=44, cursor=True, t=0.0, highlight=None):
        """Typed text on screen. progress 0..1 of total characters."""
        x0, y0, x1, y1 = self.screen
        layer = canvas(int(x1 - x0) * SS, int(y1 - y0) * SS)
        d = ImageDraw.Draw(layer)
        f = font("bold", size * SS)
        total = sum(len(l) for l in lines)
        n = int(round(total * progress))
        y = 34 * SS
        lh = line_h(f) * 1.15
        last = (40 * SS, y)
        for i, l in enumerate(lines):
            if n <= 0:
                break
            s = l[:n]; n -= len(l)
            colr = col(self.pal, "ink")
            if highlight is not None and i == highlight:
                w = text_w(f, l)
                rrect(d, (30 * SS, y - 4 * SS, 50 * SS + w, y + lh - 6 * SS), 14 * SS,
                      fill=col(self.pal, "primary", 170))
            d.text((40 * SS, y), s, font=f, fill=colr)
            last = (40 * SS + text_w(f, s), y)
            y += lh
        if cursor and (int(t * 2.5) % 2 == 0):
            d.rectangle([last[0] + 6 * SS, last[1] + 6 * SS, last[0] + 12 * SS, last[1] + lh - 16 * SS],
                        fill=col(self.pal, "accent"))
        return finish(layer)


# ================================================================ studio (retro computer with an app window)
def _cursor(d, x, y, s, pal):
    pts = [(x, y), (x, y + s), (x + s * .28, y + s * .74), (x + s * .5, y + s * 1.1), (x + s * .64, y + s * 1.03),
           (x + s * .43, y + s * .68), (x + s * .78, y + s * .68)]
    d.polygon(pts, fill=col(pal, "ink"))
    inner = [(x + s * .1, y + s * .2), (x + s * .1, y + s * .8), (x + s * .3, y + s * .6),
             (x + s * .5, y + s * .98), (x + s * .56, y + s * .95), (x + s * .38, y + s * .58), (x + s * .62, y + s * .58)]
    d.polygon(inner, fill=col(pal, "white"))


class Studio:
    """Pastel retro computer showing an app window: title bar, sidebar menu, main area.
    Main area content kinds: drop (dashed box + phone with an image), list (checklist that
    reveals item by item), image (one big picture), text (big heading only)."""

    def __init__(self, pal, w=800, title="CONTENT STUDIO", menu=(), color="primary", accent="accent",
                 keyboard=True):
        self.pal, self.w, self.menu, self.title = pal, w, list(menu), title
        self.color, self.accent = color, accent
        W = w * SS
        sh = int(w * .74) * SS  # monitor height
        H = sh + (int(w * .26) * SS if keyboard else 0)
        img = canvas(W, H)
        d = ImageDraw.Draw(img)
        c = col(pal, color)
        light = _lighten(c, .38)
        rrect(d, (0, 0, W - 1, sh - 1), 46 * SS, fill=c)
        rrect(d, (12 * SS, 12 * SS, W - 12 * SS, sh - 12 * SS), 38 * SS, outline_c=light, width=5 * SS)
        # vents + power led under the screen
        for k in range(3):
            for r in range(2):
                x = 70 * SS + k * 26 * SS; y = sh - 64 * SS + r * 24 * SS
                d.ellipse([x - 7 * SS, y - 7 * SS, x + 7 * SS, y + 7 * SS], fill=_darken(c, .15))
                x2 = W - 70 * SS - k * 26 * SS
                d.ellipse([x2 - 7 * SS, y - 7 * SS, x2 + 7 * SS, y + 7 * SS], fill=_darken(c, .15))
        rrect(d, (W * .38, sh - 58 * SS, W * .62, sh - 40 * SS), 9 * SS, fill=_darken(c, .2))
        # window
        win = (40 * SS, 40 * SS, W - 40 * SS, sh - 100 * SS)
        rrect(d, win, 22 * SS, fill=col(pal, "white"))
        bar_h = 48 * SS
        rrect(d, (win[0], win[1], win[2], win[1] + bar_h), 22 * SS, fill=col(pal, "cream"))
        d.rectangle([win[0], win[1] + bar_h - 20 * SS, win[2], win[1] + bar_h], fill=col(pal, "cream"))
        d.line([(win[0], win[1] + bar_h), (win[2], win[1] + bar_h)], fill=_lighten(c, .1), width=3 * SS)
        for k, cc in enumerate((col(pal, "accent"), col(pal, "secondary"), col(pal, "primary"))):
            x = win[0] + 30 * SS + k * 28 * SS
            d.ellipse([x - 8 * SS, win[1] + 16 * SS, x + 8 * SS, win[1] + 32 * SS], fill=cc)
        f = font("bold", 22 * SS)
        d.text((win[0] + 130 * SS, win[1] + 10 * SS), "• " + title, font=f, fill=col(pal, "ink"))
        if keyboard:
            ky = sh + 18 * SS
            d.polygon([(W * .08, ky), (W * .92, ky), (W, H - 1), (0, H - 1)], fill=c)
            kb = (W * .1, ky + 22 * SS, W * .9, H - 26 * SS)
            rrect(d, kb, 22 * SS, fill=light)
            cols_n, rows_n = 12, 3
            kw = (kb[2] - kb[0] - 30 * SS) / cols_n; kh = (kb[3] - kb[1] - 20 * SS) / rows_n
            for r in range(rows_n):
                for k in range(cols_n):
                    x0 = kb[0] + 15 * SS + k * kw; y0 = kb[1] + 10 * SS + r * kh
                    rrect(d, (x0 + 4 * SS, y0 + 4 * SS, x0 + kw - 4 * SS, y0 + kh - 4 * SS), 8 * SS,
                          fill=col(pal, "white"))
        self.base = img  # supersampled
        self.win = win
        self.bar_h = bar_h
        self.side_w = int((win[2] - win[0]) * .33)
        self.cache = {}
        self.img_cache = {}

    def _image(self, path, w):
        key = (path, w)
        if key not in self.img_cache:
            im = Image.open(path).convert("RGBA")
            im = im.resize((int(w), int(im.height * w / im.width)), Image.LANCZOS)
            from core import outline
            self.img_cache[key] = outline(im, max(6, int(w * .04)))
        return self.img_cache[key]

    def frame(self, step, lt, cursor=None, click=0.0):
        """step: dict(active, heading, sub, content). lt: seconds since step start."""
        pal = self.pal
        content = step.get("content", {})
        kind = content.get("kind", "text")
        n_items = len(content.get("items", []))
        gap = content.get("gap", 0.35)
        shown = min(n_items, int(lt / gap) + 1) if kind == "list" else 0
        hl = content.get("highlight") if (kind == "list" and lt >= content.get("highlight_at", 99)) else None
        key = (id(step), shown, hl)
        if key not in self.cache:
            img = self.base.copy()
            d = ImageDraw.Draw(img)
            win, S2 = self.win, SS
            top = win[1] + self.bar_h
            # sidebar
            sx0, sx1 = win[0], win[0] + self.side_w
            d.rectangle([sx0, top, sx1, win[3] - 22 * S2], fill=_lighten(col(pal, self.color), .7))
            d.line([(sx1, top), (sx1, win[3])], fill=_lighten(col(pal, self.color), .3), width=3 * S2)
            fm = font("bold", 30 * S2)
            for i, m in enumerate(self.menu):
                y = top + 24 * S2 + i * 62 * S2
                if i == step.get("active"):
                    rrect(d, (sx0 + 10 * S2, y - 8 * S2, sx1 - 10 * S2, y + 48 * S2), 22 * S2,
                          fill=col(pal, self.accent))
                    d.text((sx0 + 24 * S2, y), m, font=fm, fill=col(pal, "white"))
                else:
                    d.text((sx0 + 24 * S2, y), m, font=fm, fill=col(pal, "ink"))
            # main area
            mx0, mx1 = sx1 + 30 * S2, win[2] - 30 * S2
            y = top + 22 * S2
            fh = font("display", 54 * S2)
            if step.get("heading"):
                for l in wrap(step["heading"], fh, mx1 - mx0):
                    d.text((mx0, y), l, font=fh, fill=col(pal, "ink")); y += line_h(fh) * .82
            if step.get("sub"):
                fs = font("bold", 25 * S2)
                d.text((mx0, y + 2 * S2), step["sub"], font=fs, fill=col(pal, "primary_dark")); y += 44 * S2
            y += 10 * S2
            box = (mx0, y, mx1, win[3] - 40 * S2)
            if kind == "drop":
                # dashed box
                dc = col(pal, "primary_dark")
                x0, y0, x1, y1 = box
                dash = 18 * S2
                for xx in range(int(x0 + 20 * S2), int(x1 - 20 * S2), int(dash * 2)):
                    d.line([(xx, y0), (xx + dash, y0)], fill=dc, width=4 * S2)
                    d.line([(xx, y1), (xx + dash, y1)], fill=dc, width=4 * S2)
                for yy in range(int(y0 + 20 * S2), int(y1 - 20 * S2), int(dash * 2)):
                    d.line([(x0, yy), (x0, yy + dash)], fill=dc, width=4 * S2)
                    d.line([(x1, yy), (x1, yy + dash)], fill=dc, width=4 * S2)
                ph = (y1 - y0) * .8; pw = ph * .56
                pcx, pcy = (x0 + x1) / 2, (y0 + y1) / 2
                rrect(d, (pcx - pw / 2, pcy - ph / 2, pcx + pw / 2, pcy + ph / 2), 18 * S2,
                      fill=col(pal, "primary"), outline_c=col(pal, "primary_dark"), width=4 * S2)
                if content.get("image"):
                    im = self._image(content["image"], pw * .9)
                    img.alpha_composite(im, (int(pcx - im.width / 2), int(pcy + ph / 2 - im.height - 6 * S2)))
                self.drop_center = (pcx / S2, pcy / S2)
            elif kind == "list":
                fl = font("bold", 34 * S2)
                for i, it in enumerate(content.get("items", [])[:shown]):
                    yy = box[1] + i * 60 * S2
                    if hl == i:
                        rrect(d, (box[0] - 8 * S2, yy - 4 * S2, box[2], yy + 52 * S2), 16 * S2,
                              fill=col(pal, "primary", 170))
                    rrect(d, (box[0], yy + 4 * S2, box[0] + 32 * S2, yy + 36 * S2), 8 * S2,
                          outline_c=col(pal, "primary_dark"), width=4 * S2)
                    icon(d, "check", box[0] + 16 * S2, yy + 20 * S2, 30 * S2, col(pal, "accent"), None)
                    d.text((box[0] + 48 * S2, yy), it, font=fl, fill=col(pal, "ink"))
            elif kind == "image" and content.get("image"):
                bw = min(box[2] - box[0], (box[3] - box[1]) * 1.1)
                im = self._image(content["image"], bw * .8)
                img.alpha_composite(im, (int((box[0] + box[2]) / 2 - im.width / 2),
                                         int((box[1] + box[3]) / 2 - im.height / 2)))
            self.cache = {key: img}
        img = self.cache[key]
        if cursor is not None:
            img = img.copy()
            d = ImageDraw.Draw(img)
            cs = 42 * SS * (1 - 0.15 * math.sin(clamp_(click) * math.pi))
            _cursor(d, cursor[0] * SS, cursor[1] * SS, cs, pal)
        out = finish(img)
        return out


def clamp_(x):
    return max(0.0, min(1.0, x))
