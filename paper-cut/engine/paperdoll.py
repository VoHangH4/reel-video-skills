"""Paper doll: a jointed cut-paper puppet (brad pins at the joints), animated by forward kinematics.

Each body part is its own paper sticker (paper grain, white die-cut edge, soft shadow) and rotates
around its pin. Motion can be stepped ('on twos', 12 fps) for a hand-made stop-motion feel.
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from core import SS, canvas, finish, col, outline, shadow


def _paper(img, amount=10, seed=1):
    """Paper grain + faint fibres on the coloured area of a part."""
    rng = np.random.default_rng(seed)
    a = np.array(img).astype(np.int16)
    h, w = a.shape[:2]
    n = rng.normal(0, amount, (h, w))
    fib = np.zeros((h, w))
    for _ in range(max(4, w * h // 9000)):
        y = rng.integers(0, h); x0 = rng.integers(0, w); ln = rng.integers(10, 40)
        fib[y, x0:x0 + ln] -= rng.uniform(4, 10)
    n = n + fib
    a[..., :3] = np.clip(a[..., :3] + n[..., None], 0, 255)
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def _part(draw_fn, w, h, border=5, seed=1):
    img = canvas(w * SS, h * SS)
    draw_fn(ImageDraw.Draw(img), w * SS, h * SS)
    img = finish(img)
    img = _paper(img, seed=seed)
    pad = border + 2
    big = canvas(img.width + pad * 2, img.height + pad * 2)
    big.alpha_composite(img, (pad, pad))
    big = outline(big, border) if border else big
    off = (big.width - img.width) / 2  # outline() pads symmetrically
    return big, off


def _rot(vx, vy, deg):
    r = math.radians(deg)
    # PIL rotates counter-clockwise on screen (y down): point (x, y) -> (x cos + y sin, -x sin + y cos)
    return vx * math.cos(r) + vy * math.sin(r), -vx * math.sin(r) + vy * math.cos(r)


class PaperDoll:
    def __init__(self, pal, h=800, outfit="primary", outfit2="secondary_dark", skin="skin", hair="hair",
                 face=None, expression="smile", hairstyle="bob", glasses=False, seed=3):
        self.pal = pal
        u = h / 10.0  # body unit
        self.u = u
        sc, oc, o2, hc, ink = col(pal, skin), col(pal, outfit), col(pal, outfit2), col(pal, hair), col(pal, "ink")
        P = {}

        # --- torso (dress/shirt), pivot = hips centre (bottom), attach neck/shoulders/hips
        tw, th = int(u * 2.6), int(u * 3.0)

        def torso(d, W, H):
            d.polygon([(W * .2, 0), (W * .8, 0), (W, H * .92), (0, H * .92)], fill=oc)
            d.rounded_rectangle([0, H * .78, W, H], radius=H * .08, fill=oc)
            d.rectangle([W * .1, H * .55, W * .9, H * .63], fill=o2)  # belt / ribbon
            d.ellipse([W * .44, H * .1, W * .56, H * .2], fill=o2)  # button
            d.ellipse([W * .44, H * .3, W * .56, H * .4], fill=o2)
        P["torso"] = _part(torso, tw, th, seed=seed)
        self.tw, self.th = tw, th

        # --- head
        hw = int(u * 2.9)
        hh = int(u * 3.0)
        self.face_img = None
        if face:
            fi = Image.open(face).convert("RGBA")
            fw = int(u * 3.0)
            fi = fi.resize((fw, int(fi.height * fw / fi.width)), Image.LANCZOS)
            pad = 8
            big = canvas(fi.width + pad * 2, fi.height + pad * 2)
            big.alpha_composite(fi, (pad, pad))
            P["head"] = (outline(big, 6), (outline(big, 6).width - fi.width) / 2)
            self.head_size = fi.size
        else:
            def head(d, W, H):
                r = W * .42
                cx, cy = W / 2, H * .55
                if hairstyle in ("bob", "long"):
                    d.rounded_rectangle([cx - r * 1.12, cy - r * 1.05, cx + r * 1.12, cy + r * (1.25 if hairstyle == "long" else .8)],
                                        radius=r * .5, fill=hc)
                d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=sc)
                d.pieslice([cx - r * 1.08, cy - r * 1.12, cx + r * 1.08, cy + r * .55], 180, 360, fill=hc)
                if hairstyle == "bun":
                    d.ellipse([cx - r * .4, cy - r * 1.55, cx + r * .4, cy - r * .75], fill=hc)
                ey = cy + r * .15
                for s in (-1, 1):
                    ex = cx + s * r * .38
                    if expression == "happy":
                        d.arc([ex - r * .15, ey - r * .12, ex + r * .15, ey + r * .14], 200, 340, fill=ink, width=int(r * .08))
                    else:
                        d.ellipse([ex - r * .09, ey - r * .13, ex + r * .09, ey + r * .13], fill=ink)
                    d.ellipse([ex - r * .16 + s * r * .05, ey + r * .24, ex + r * .16 + s * r * .05, ey + r * .38],
                              fill=col(pal, "primary", 190))
                    if glasses:
                        d.ellipse([ex - r * .25, ey - r * .25, ex + r * .25, ey + r * .25], outline=col(pal, "primary_dark"),
                                  width=int(r * .05))
                d.arc([cx - r * .18, cy + r * .38, cx + r * .18, cy + r * .62], 10, 170, fill=ink, width=int(r * .07))
            P["head"] = _part(head, hw, hh, seed=seed + 1)
            self.head_size = (hw, hh)

        # --- limbs: rounded strips; hands/shoes drawn on the lower parts
        lw = int(u * .62)
        ul, ll = int(u * 1.45), int(u * 1.55)

        def upper_arm(d, W, H):
            d.rounded_rectangle([0, 0, W, H], radius=W * .5, fill=oc)  # sleeve

        def fore_arm(d, W, H):
            d.rounded_rectangle([W * .08, 0, W * .92, H * .8], radius=W * .45, fill=sc)
            d.ellipse([0, H * .66, W, H], fill=sc)  # hand

        def thigh(d, W, H):
            d.rounded_rectangle([0, 0, W, H], radius=W * .5, fill=sc)

        def shin(d, W, H):
            d.rounded_rectangle([W * .05, 0, W * .95, H * .78], radius=W * .45, fill=sc)
            d.rounded_rectangle([0, H * .68, W * 1.0, H], radius=W * .3, fill=o2)  # shoe
        P["uarm"] = _part(upper_arm, lw, ul, border=4, seed=seed + 2)
        P["farm"] = _part(fore_arm, lw, ll, border=4, seed=seed + 3)
        P["thigh"] = _part(thigh, int(lw * 1.1), int(u * 1.5), border=4, seed=seed + 4)
        P["shin"] = _part(shin, int(lw * 1.15), int(u * 1.7), border=4, seed=seed + 5)
        self.P = P
        self.lw, self.ul, self.ll = lw, ul, ll
        self.pin = col(pal, "secondary_dark")

    # place a part: sprite with pivot (px, py) in *drawn* coords (before outline pad) at world (wx, wy)
    def _place(self, layer, key, pivot, wx, wy, ang):
        spr, off = self.P[key]
        px, py = pivot[0] + off, pivot[1] + off
        cx, cy = spr.width / 2, spr.height / 2
        r = spr.rotate(ang, resample=Image.BICUBIC, expand=True)
        vx, vy = _rot(px - cx, py - cy, ang)
        layer.alpha_composite(r, (int(round(wx - (r.width / 2 + vx))), int(round(wy - (r.height / 2 + vy)))))

    def _pin(self, d, x, y):
        r = max(4, self.u * .1)
        d.ellipse([x - r, y - r, x + r, y + r], fill=self.pin, outline=(255, 255, 255, 255), width=2)

    def pose(self, motion, t):
        """Joint angles in degrees (positive = counter-clockwise on screen)."""
        s = math.sin
        A = dict(body=0, head=0, ls=-8, le=6, rs=8, re=-6, lh=0, lk=0, rh=0, rk=0, lift=0)
        w = 2 * math.pi
        if motion == "idle":
            A.update(body=2 * s(w * .5 * t), head=4 * s(w * .5 * t + 1), ls=-10 + 3 * s(w * .5 * t), rs=10 - 3 * s(w * .5 * t))
        elif motion == "wave":
            A.update(body=2 * s(w * .5 * t), head=6 * s(w * .5 * t), ls=-12, le=8, rs=150, re=-30 + 28 * s(w * 1.6 * t))
        elif motion == "walk":
            k = s(w * 1.0 * t)
            A.update(body=2 * k, head=-3 * k, ls=-28 * k, le=12 + 8 * k, rs=28 * k, re=-12 + 8 * k,
                     lh=26 * k, lk=-max(0, 30 * -k), rh=-26 * k, rk=-max(0, 30 * k), lift=abs(k) * self.u * .15)
        elif motion == "dance":
            k = s(w * 1.0 * t)
            A.update(body=8 * k, head=-10 * k, ls=-120 + 30 * k, le=40 * k, rs=120 + 30 * k, re=40 * k,
                     lh=10 * k, rh=10 * k, lk=-8, rk=-8, lift=abs(s(w * 2 * t)) * self.u * .25)
        elif motion == "cheer":
            k = s(w * 1.6 * t)
            A.update(head=5 * k, ls=-150 + 12 * k, le=-15, rs=150 - 12 * k, re=15, lift=max(0, k) * self.u * .4)
        elif motion == "jump":
            ph = (t * 1.1) % 1.0
            air = max(0.0, math.sin(ph * math.pi))
            A.update(ls=-30 - 120 * air, rs=30 + 120 * air, lh=-25 * (1 - air), rh=25 * (1 - air), lk=30 * (1 - air),
                     rk=-30 * (1 - air), lift=air * self.u * 2.2)
        elif motion == "think":
            A.update(head=12, rs=135, re=95, ls=-10, body=-3 + 2 * s(w * .4 * t))
        return A

    def frame(self, motion, t, steps=12, flip=False):
        if steps:
            t = math.floor(t * steps) / steps
        u = self.u
        W, H = int(u * 9), int(u * 12)
        layer = canvas(W, H)
        A = self.pose(motion, t)
        hip = (W / 2, H * .66 - A["lift"])
        tw, th = self.tw, self.th
        body = A["body"]

        def from_hip(dx, dy):
            vx, vy = _rot(dx, dy, body)
            return hip[0] + vx, hip[1] + vy
        # torso pivot = bottom centre (hips)
        neck = from_hip(0, -th * .97)
        lsh, rsh = from_hip(-tw * .3, -th * .9), from_hip(tw * .3, -th * .9)
        lhp, rhp = from_hip(-tw * .2, -th * .05), from_hip(tw * .2, -th * .05)
        lw, ul, ll = self.lw, self.ul, self.ll
        d = ImageDraw.Draw(layer)

        def limb(up, lo, root, a1, a2, up_len, upw):
            self._place(layer, up, (upw / 2, upw / 2), root[0], root[1], a1)
            vx, vy = _rot(0, up_len - upw / 2, a1)
            joint = (root[0] + vx, root[1] + vy)
            self._place(layer, lo, (self.P[lo][0].width / 2 - self.P[lo][1], lw / 2), joint[0], joint[1], a1 + a2)
            return joint
        # back limbs first (left side), then torso, then right limbs, then head
        tl = int(u * 1.5)
        j1 = limb("thigh", "shin", lhp, body + A["lh"], A["lk"], tl, int(lw * 1.1))
        j2 = limb("uarm", "farm", lsh, body + A["ls"], A["le"], ul, lw)
        self._place(layer, "torso", (tw / 2, th), hip[0], hip[1], body)
        j3 = limb("thigh", "shin", rhp, body + A["rh"], A["rk"], tl, int(lw * 1.1))
        j4 = limb("uarm", "farm", rsh, body + A["rs"], A["re"], ul, lw)
        hw, hh = self.head_size
        self._place(layer, "head", (hw / 2, hh * .96), neck[0], neck[1], body + A["head"])
        for p in (lsh, rsh, lhp, rhp, j1, j2, j3, j4):
            self._pin(d, *p)
        if flip:
            layer = layer.transpose(Image.FLIP_LEFT_RIGHT)
        return shadow(layer, (0, 10), 10, 60)
