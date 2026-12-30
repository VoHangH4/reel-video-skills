"""Paper-cut collage kit: cut-paper objects (grain, white die-cut edge, drop shadow) and craft backgrounds
(green cutting mat, crumpled kraft paper, yellow swirl). All drawn in code, original shapes.

Object kinds: laptop, clapper, phone, mic, camera, book, magnifier, chart, papers, bulb, megaphone, trophy,
check, cross, arrow, plane, flower, question, exclaim, heart, star, calendar, clock, coin, target, pencil, note.
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from core import SS, canvas, finish, outline, shadow, font, text_w, line_h, wrap, hex2rgba

PAPER = {
    "orange": "#F07B2C", "yellow": "#F6CE4B", "cream": "#FBF3E2", "white": "#FFFFFF", "gray": "#B9BCC2",
    "dark": "#2B2B2E", "green": "#4C8B5B", "blue": "#5B9BD5", "pink": "#F4A6C0", "red": "#E2574C",
    "kraft": "#C8A06A", "mat": "#3F5E4A", "swirl": "#F6D35B", "swirl_line": "#3A3A3A",
    "mat_line": "#5C7B66", "mat_line2": "#6E8C77",
}


THEMES = {
    "classic": dict(PAPER, swirl="#F6D35B", swirl_line="#3A3A3A", mat_line="#5C7B66", mat_line2="#6E8C77"),
    "pastel": {"orange": "#F59DBE", "yellow": "#FFE3A3", "cream": "#FFF6EC", "white": "#FFFFFF", "gray": "#D5D8E2",
               "dark": "#4B3F5C", "green": "#9ED7B6", "blue": "#A8D3F2", "pink": "#F7B8CF", "red": "#F28C9A",
               "kraft": "#F6D9C6", "mat": "#BFE3D1", "swirl": "#FAD2E0", "swirl_line": "#E68CAF",
               "mat_line": "#D9F0E4", "mat_line2": "#FFFFFF"},
}


def set_theme(name):
    PAPER.clear(); PAPER.update(THEMES.get(name, THEMES["classic"]))


def C(name, a=255):
    return hex2rgba(PAPER.get(name, name), a)


def grain(img, amount=9, seed=0):
    rng = np.random.default_rng(seed)
    a = np.array(img).astype(np.int16)
    h, w = a.shape[:2]
    n = rng.normal(0, amount, (h, w))
    a[..., :3] = np.clip(a[..., :3] + n[..., None], 0, 255)
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def _finish_obj(img, border=10, seed=0):
    img = grain(finish(img), seed=seed)
    pad = border + 4
    big = canvas(img.width + pad * 2, img.height + pad * 2)
    big.alpha_composite(img, (pad, pad))
    return shadow(outline(big, border), (6, 12), 10, 85)


def obj(kind, size=300, color="orange", seed=0, label=None):
    S = int(size * SS)
    img = canvas(S, S)
    d = ImageDraw.Draw(img)
    o, y, cr, wh, gr, dk = C(color), C("yellow"), C("cream"), C("white"), C("gray"), C("dark")
    L = lambda v: v * S  # noqa: E731
    if kind == "laptop":
        d.rounded_rectangle([L(.14), L(.12), L(.86), L(.62)], radius=L(.04), fill=gr)
        d.rectangle([L(.19), L(.17), L(.81), L(.57)], fill=dk)
        d.polygon([(L(.43), L(.29)), (L(.43), L(.47)), (L(.58), L(.38))], fill=o)
        d.polygon([(L(.06), L(.66)), (L(.94), L(.66)), (L(.99), L(.76)), (L(.01), L(.76))], fill=C("#D5D7DB"))
        d.rectangle([L(.4), L(.66), L(.6), L(.69)], fill=gr)
    elif kind == "clapper":
        d.rectangle([L(.12), L(.38), L(.88), L(.86)], fill=dk)
        top = [(L(.1), L(.2)), (L(.86), L(.08)), (L(.9), L(.24)), (L(.14), L(.36))]
        d.polygon(top, fill=dk)
        for k in range(4):
            x = .18 + k * .18
            d.polygon([(L(x), L(.19 - k * .028)), (L(x + .08), L(.175 - k * .028)), (L(x + .12), L(.33 - k * .028)),
                       (L(x + .04), L(.345 - k * .028))], fill=wh)
        for k in range(3):
            d.rectangle([L(.2), L(.5 + k * .1), L(.8), L(.53 + k * .1)], fill=C("#55565C"))
    elif kind == "phone":
        d.rounded_rectangle([L(.3), L(.06), L(.7), L(.94)], radius=L(.07), fill=dk)
        d.rounded_rectangle([L(.33), L(.12), L(.67), L(.86)], radius=L(.04), fill=o)
        d.polygon([(L(.45), L(.4)), (L(.45), L(.58)), (L(.58), L(.49))], fill=wh)
    elif kind == "mic":
        d.rounded_rectangle([L(.36), L(.06), L(.64), L(.5)], radius=L(.14), fill=gr)
        for k in range(5):
            d.line([(L(.38), L(.14 + k * .07)), (L(.62), L(.14 + k * .07))], fill=C("#8D9097"), width=int(L(.012)))
        d.arc([L(.28), L(.22), L(.72), L(.62)], 0, 180, fill=dk, width=int(L(.035)))
        d.rectangle([L(.48), L(.6), L(.52), L(.84)], fill=dk)
        d.rounded_rectangle([L(.3), L(.82), L(.7), L(.9)], radius=L(.03), fill=dk)
    elif kind == "camera":
        d.rounded_rectangle([L(.08), L(.28), L(.92), L(.8)], radius=L(.06), fill=dk)
        d.rectangle([L(.2), L(.2), L(.42), L(.3)], fill=dk)
        d.ellipse([L(.32), L(.34), L(.68), L(.72)], fill=gr)
        d.ellipse([L(.4), L(.42), L(.6), L(.64)], fill=C("#3A5A7A"))
        d.ellipse([L(.76), L(.34), L(.84), L(.42)], fill=o)
    elif kind == "book":
        d.polygon([(L(.5), L(.24)), (L(.06), L(.14)), (L(.06), L(.78)), (L(.5), L(.88))], fill=cr)
        d.polygon([(L(.5), L(.24)), (L(.94), L(.14)), (L(.94), L(.78)), (L(.5), L(.88))], fill=wh)
        for k in range(5):
            yy = .3 + k * .1
            d.line([(L(.12), L(yy - .04)), (L(.42), L(yy + .03))], fill=gr, width=int(L(.012)))
            d.line([(L(.58), L(yy + .03)), (L(.88), L(yy - .04))], fill=gr, width=int(L(.012)))
        d.polygon([(L(.5), L(.88)), (L(.06), L(.78)), (L(.06), L(.84)), (L(.5), L(.94)), (L(.94), L(.84)), (L(.94), L(.78))],
                  fill=o)
    elif kind == "magnifier":
        d.line([(L(.6), L(.6)), (L(.9), L(.9))], fill=o, width=int(L(.11)))
        d.ellipse([L(.08), L(.08), L(.68), L(.68)], fill=dk)
        d.ellipse([L(.14), L(.14), L(.62), L(.62)], fill=C("#DCEEF7"))
        d.arc([L(.2), L(.2), L(.5), L(.5)], 190, 260, fill=wh, width=int(L(.03)))
    elif kind == "chart":
        d.rectangle([L(.12), L(.1), L(.88), L(.9)], fill=wh)
        for k, hh in enumerate((.25, .42, .3, .6)):
            x = .2 + k * .17
            d.rectangle([L(x), L(.82 - hh), L(x + .11), L(.82)], fill=o if k == 3 else gr)
        d.line([(L(.18), L(.82)), (L(.84), L(.82))], fill=dk, width=int(L(.015)))
    elif kind == "papers":
        rng = np.random.default_rng(seed)
        for k in range(3):
            pg = canvas(S, S)
            pd = ImageDraw.Draw(pg)
            pd.rectangle([L(.16), L(.08), L(.84), L(.92)], fill=wh if k == 2 else cr)
            for j in range(6):
                pd.line([(L(.24), L(.22 + j * .1)), (L(.76 - (j % 3) * .08), L(.22 + j * .1))], fill=gr, width=int(L(.015)))
            pg = pg.rotate(float(rng.uniform(-14, 14)), resample=Image.BICUBIC)
            img.alpha_composite(pg)
    elif kind == "bulb":
        d.ellipse([L(.2), L(.06), L(.8), L(.66)], fill=y)
        d.rectangle([L(.36), L(.6), L(.64), L(.78)], fill=y)
        for k in range(3):
            d.rectangle([L(.36), L(.74 + k * .06), L(.64), L(.78 + k * .06)], fill=gr if k % 2 == 0 else C("#9A9DA3"))
        d.arc([L(.32), L(.2), L(.68), L(.56)], 200, 340, fill=wh, width=int(L(.03)))
    elif kind == "megaphone":
        d.polygon([(L(.18), L(.38)), (L(.82), L(.12)), (L(.82), L(.88)), (L(.18), L(.62))], fill=o)
        d.rectangle([L(.08), L(.38), L(.22), L(.62)], fill=dk)
        d.ellipse([L(.74), L(.12), L(.9), L(.88)], fill=C("#C85E1C"))
        d.rectangle([L(.28), L(.58), L(.36), L(.82)], fill=dk)
    elif kind == "trophy":
        d.pieslice([L(.2), L(.02), L(.8), L(.66)], 0, 180, fill=y)
        d.rectangle([L(.2), L(.18), L(.8), L(.36)], fill=y)
        for sgn in (-1, 1):
            cx = .5 + sgn * .32
            d.arc([L(cx - .12), L(.18), L(cx + .12), L(.46)], 90 if sgn < 0 else 270, 270 if sgn < 0 else 90, fill=y,
                  width=int(L(.05)))
        d.rectangle([L(.44), L(.62), L(.56), L(.78)], fill=y)
        d.rounded_rectangle([L(.28), L(.76), L(.72), L(.92)], radius=L(.03), fill=dk)
        d.text((L(.42), L(.12)), "1", font=font("heavy", int(L(.22))), fill=o)
    elif kind in ("check", "cross"):
        d.ellipse([L(.08), L(.08), L(.92), L(.92)], fill=C("green") if kind == "check" else C("red"))
        if kind == "check":
            d.line([(L(.28), L(.52)), (L(.44), L(.68)), (L(.74), L(.34))], fill=wh, width=int(L(.1)), joint="curve")
        else:
            d.line([(L(.32), L(.32)), (L(.68), L(.68))], fill=wh, width=int(L(.1)))
            d.line([(L(.68), L(.32)), (L(.32), L(.68))], fill=wh, width=int(L(.1)))
    elif kind == "arrow":
        d.polygon([(L(.1), L(.4)), (L(.58), L(.4)), (L(.58), L(.2)), (L(.92), L(.5)), (L(.58), L(.8)), (L(.58), L(.6)),
                   (L(.1), L(.6))], fill=o)
    elif kind == "plane":
        d.polygon([(L(.05), L(.5)), (L(.95), L(.18)), (L(.46), L(.62))], fill=wh)
        d.polygon([(L(.46), L(.62)), (L(.95), L(.18)), (L(.52), L(.86))], fill=C("#E4E6EA"))
        d.polygon([(L(.46), L(.62)), (L(.52), L(.86)), (L(.4), L(.7))], fill=gr)
    elif kind == "flower":
        for i in range(10):
            a = i * math.pi / 5
            x, yy = .5 + .28 * math.cos(a), .5 + .28 * math.sin(a)
            d.ellipse([L(x - .14), L(yy - .14), L(x + .14), L(yy + .14)], fill=o)
        d.ellipse([L(.36), L(.36), L(.64), L(.64)], fill=y)
    elif kind in ("question", "exclaim"):
        d.rounded_rectangle([L(.12), L(.1), L(.88), L(.74)], radius=L(.16), fill=o if kind == "question" else y)
        d.polygon([(L(.3), L(.7)), (L(.48), L(.7)), (L(.26), L(.92))], fill=o if kind == "question" else y)
        ch = "?" if kind == "question" else "!"
        f = font("heavy", int(L(.48)))
        d.text((L(.5) - text_w(f, ch) / 2, L(.1)), ch, font=f, fill=wh if kind == "question" else dk)
    elif kind == "heart":
        r = .22
        d.ellipse([L(.08), L(.14), L(.08 + 2 * r), L(.14 + 2 * r)], fill=C("red"))
        d.ellipse([L(.92 - 2 * r), L(.14), L(.92), L(.14 + 2 * r)], fill=C("red"))
        d.polygon([(L(.1), L(.42)), (L(.9), L(.42)), (L(.5), L(.88))], fill=C("red"))
    elif kind == "star":
        pts = [(L(.5 + .44 * (1 if i % 2 == 0 else .45) * math.cos(-math.pi / 2 + i * math.pi / 5)),
                L(.52 + .44 * (1 if i % 2 == 0 else .45) * math.sin(-math.pi / 2 + i * math.pi / 5))) for i in range(10)]
        d.polygon(pts, fill=y)
    elif kind == "calendar":
        d.rectangle([L(.1), L(.16), L(.9), L(.9)], fill=wh)
        d.rectangle([L(.1), L(.16), L(.9), L(.34)], fill=o)
        for i in range(4):
            for j in range(3):
                x, yy = .2 + i * .19, .44 + j * .15
                d.rectangle([L(x), L(yy), L(x + .1), L(yy + .08)], fill=gr)
    elif kind == "clock":
        d.ellipse([L(.08), L(.08), L(.92), L(.92)], fill=o)
        d.ellipse([L(.16), L(.16), L(.84), L(.84)], fill=wh)
        d.line([(L(.5), L(.5)), (L(.5), L(.26))], fill=dk, width=int(L(.05)))
        d.line([(L(.5), L(.5)), (L(.68), L(.58))], fill=dk, width=int(L(.05)))
    elif kind == "coin":
        d.ellipse([L(.1), L(.1), L(.9), L(.9)], fill=y)
        d.ellipse([L(.2), L(.2), L(.8), L(.8)], outline=C("#D9A92A"), width=int(L(.04)))
        f = font("heavy", int(L(.4)))
        d.text((L(.5) - text_w(f, "$") / 2, L(.24)), "$", font=f, fill=C("#B07F12"))
    elif kind == "target":
        for k, cc in enumerate((C("red"), wh, C("red"), wh, C("red"))):
            r = .42 - k * .08
            d.ellipse([L(.5 - r), L(.5 - r), L(.5 + r), L(.5 + r)], fill=cc)
    elif kind == "pencil":
        d.polygon([(L(.12), L(.78)), (L(.7), L(.2)), (L(.82), L(.32)), (L(.24), L(.9))], fill=y)
        d.polygon([(L(.12), L(.78)), (L(.24), L(.9)), (L(.06), L(.96))], fill=C("#E8C79A"))
        d.polygon([(L(.7), L(.2)), (L(.78), L(.12)), (L(.9), L(.24)), (L(.82), L(.32))], fill=C("pink"))
    elif kind == "note":  # sticky note with a label
        d.rectangle([L(.08), L(.08), L(.92), L(.92)], fill=C(color) if color != "orange" else y)
    else:
        d.ellipse([L(.1), L(.1), L(.9), L(.9)], fill=o)
    if label:
        f = font("heavy", int(L(.16 if kind == "note" else .13)))
        lines = wrap(label, f, L(.8))
        lh = line_h(f) * .95
        y0 = L(.5) - lh * len(lines) / 2 if kind == "note" else L(.04)
        for ln in lines:
            d.text((L(.5) - text_w(f, ln) / 2, y0), ln, font=f, fill=dk)
            y0 += lh
    return _finish_obj(img, border=max(8, size // 28), seed=seed)


def tag(text, size=44, color="yellow", ink="dark", seed=0):
    """A torn paper strip label."""
    f = font("heavy", size * SS)
    w = int(text_w(f, text)) + 50 * SS
    h = int(line_h(f)) + 26 * SS
    img = canvas(w, h)
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(seed)
    pts = [(0, rng.uniform(0, 6) * SS)]
    for x in np.linspace(0, w, 14)[1:]:
        pts.append((x, rng.uniform(0, 8) * SS))
    for x in np.linspace(w, 0, 14):
        pts.append((x, h - rng.uniform(0, 8) * SS))
    d.polygon(pts, fill=C(color))
    d.text((25 * SS, 10 * SS), text, font=f, fill=C(ink))
    return _finish_obj(img, border=6, seed=seed)


# ---------------------------------------------------------------- backgrounds
def bg_mat(W, H, seed=0):
    img = Image.new("RGBA", (W, H), C("mat"))
    d = ImageDraw.Draw(img)
    g1, g2 = C("mat_line"), C("mat_line2")
    for x in range(0, W, 30):
        d.line([(x, 0), (x, H)], fill=g1 if x % 150 else g2, width=1 if x % 150 else 3)
    for y in range(0, H, 30):
        d.line([(0, y), (W, y)], fill=g1 if y % 150 else g2, width=1 if y % 150 else 3)
    for x in range(0, W, 15):  # ruler ticks along the edges
        L = 18 if x % 150 == 0 else 8
        d.line([(x, 0), (x, L)], fill=g2, width=2); d.line([(x, H - L), (x, H)], fill=g2, width=2)
    return grain(img, 7, seed)


def bg_crumpled(W, H, seed=0):
    """Crumpled kraft paper: random facets, each lit a little differently, with soft crease lines."""
    rng = np.random.default_rng(seed)
    w, h = W // 6, H // 6
    n = 140
    px, py = rng.uniform(0, w, n), rng.uniform(0, h, n)
    light = rng.uniform(-1, 1, n)
    gxs, gys = rng.uniform(-1, 1, n), rng.uniform(-1, 1, n)
    yy, xx = np.mgrid[0:h, 0:w]
    d2 = (xx[..., None] - px[None, None, :]) ** 2 + (yy[..., None] - py[None, None, :]) ** 2
    order = np.argsort(d2, axis=2)
    near, second = order[..., 0], order[..., 1]
    d_near = np.take_along_axis(d2, near[..., None], 2)[..., 0] ** .5
    d_sec = np.take_along_axis(d2, second[..., None], 2)[..., 0] ** .5
    shade = light[near] * 0.5 + (gxs[near] * (xx - px[near]) + gys[near] * (yy - py[near])) / 18
    crease = np.exp(-((d_sec - d_near) ** 2) / 2.0)  # bright/dark line where two facets meet
    m = shade * 0.07 + crease * 0.05 * np.sign(light[second] - light[near] + 1e-6)
    m = Image.fromarray(((m + 0.3) / 0.6 * 255).clip(0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
    m = np.array(m.filter(ImageFilter.GaussianBlur(5))).astype(np.float32) / 255 * 0.6 - 0.3
    col0 = np.array(C("kraft")[:3], np.float32)
    arr = col0[None, None, :] * (1 + m[..., None])
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
    return grain(img, 7, seed)


def bg_swirl(W, H, seed=0, color=None, line=None):
    color = color or PAPER["swirl"]; line = line or PAPER["swirl_line"]
    img = Image.new("RGBA", (W, H), hex2rgba(color))
    d = ImageDraw.Draw(img)
    cx, cy = W / 2, H * .45
    pts = []
    for i in range(1400):
        a = i * 0.035
        r = 30 + a * 34
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a) * 1.15))
    d.line(pts, fill=hex2rgba(line), width=7, joint="curve")
    return grain(img, 6, seed)


BACKGROUNDS = {"mat": bg_mat, "crumpled": bg_crumpled, "swirl": bg_swirl}
