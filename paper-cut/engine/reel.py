#!/usr/bin/env python3
"""Render a pastel sticker reel from a JSON spec.

  python3 engine/reel.py spec.json out.mp4                # full render
  python3 engine/reel.py spec.json out.mp4 --stills 1,4.5  # only PNG stills at those seconds
  python3 engine/reel.py spec.json out.mp4 --preview       # half-size, 15 fps quick check
"""
import argparse, json, math, os, random, subprocess, sys, tempfile, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import core
from core import (load_palette, clamp, lerp, ease_out_back, ease_out_cubic, ease_in_cubic, ease_out_bounce,
                  ease_in_out, transform, paste_center, col)
import sprites as S
import audio

IN_SFX = {"pop": "pop", "slide-left": "whoosh", "slide-right": "whoosh", "slide-up": "whoosh",
          "slide-down": "whoosh", "drop": "boing", "eject": "swoosh-up", "spin": "pop", "stamp": "pop"}


# ------------------------------------------------------------------ sprite factory
def build_sprite(el, pal):
    t = el["type"]
    if t == "title":
        return S.title(pal, el["text"], el.get("size", 120), el.get("color", "accent"), el.get("stroke", "white"),
                       el.get("max_w", 900), el.get("font", "display"))
    if t == "caption":
        return S.caption(pal, el["text"], el.get("size", 40), el.get("max_w", 820), el.get("bg", "white"),
                         el.get("fg", "ink"))
    if t == "bubble":
        return S.bubble(pal, el["text"], el.get("size", 40), el.get("max_w", 560), el.get("fill", "white"),
                        el.get("fg", "ink"), el.get("tail", "left"))
    if t == "shape":
        return S.shape(pal, el.get("kind", "heart"), el.get("size", 120), el.get("color", "accent"))
    if t == "card":
        return S.card(pal, el.get("label", ""), el.get("icon", "play"), el.get("w", 300), el.get("h", 380),
                      el.get("color", "secondary"))
    if t == "sign":
        return S.sign(pal, el["text"], el.get("w", 640), el.get("size", 70), el.get("color", "cream"),
                      el.get("ink", "ink"), el.get("tape", "secondary"))
    if t == "phone":
        return S.phone(pal, el.get("text", ""), el.get("w", 360), el.get("color", "primary"),
                       el.get("screen", "secondary"), el.get("icon", "play"))
    if t == "character":
        return S.character(pal, el.get("h", 700), el.get("hair", "hair"), el.get("outfit", "primary"),
                           el.get("glasses", True), el.get("pose", "stand"), el.get("hairstyle", "long"),
                           el.get("skin", "skin"), el.get("expression", "smile"), el.get("face"))
    if t == "paper":
        import papercut
        return papercut.obj(el.get("kind", "laptop"), el.get("size", 300), el.get("color", "orange"),
                            seed=el.get("seed", 0), label=el.get("label"))
    if t == "tag":
        import papercut
        return papercut.tag(el["text"], el.get("size", 44), el.get("color", "yellow"), el.get("ink", "dark"),
                            seed=el.get("seed", 0))
    if t == "image":
        img = Image.open(el["path"]).convert("RGBA")
        if el.get("flip"):
            img = img.transpose(Image.FLIP_LEFT_RIGHT)
        w = el.get("w", 400)
        img = img.resize((w, int(img.height * w / img.width)), Image.LANCZOS)
        return core.stickerize(img, border=el.get("border", 10)) if el.get("sticker", True) else img
    return None


# ------------------------------------------------------------------ element state
class El:
    def __init__(self, spec, pal, scene_t0, scene_dur, idx, W=1080, H=1920, stop_default=0):
        self.stop_default = stop_default
        # positions may be pixels or fractions (0..1) of the frame
        def fr(p):
            return [p[0] * W if abs(p[0]) <= 1.5 else p[0], p[1] * H if abs(p[1]) <= 1.5 else p[1]]
        for k in ("at", "from"):
            if k in spec:
                spec[k] = fr(spec[k])
        self.s = spec
        self.type = spec["type"]
        self.t0 = scene_t0 + spec.get("start", 0)
        self.t1 = scene_t0 + spec.get("end", scene_dur)
        self.scene_t0 = scene_t0
        self.at = spec.get("at", [540, 960])
        self.phase = idx * 1.7
        self.machine = None
        self.cache = {}
        if self.type == "paperdoll":
            import paperdoll
            self.doll = paperdoll.PaperDoll(pal, spec.get("h", 800), spec.get("outfit", "primary"),
                                            spec.get("outfit2", "secondary_dark"), spec.get("skin", "skin"),
                                            spec.get("hair", "hair"), spec.get("face"), spec.get("expression", "smile"),
                                            spec.get("hairstyle", "bob"), spec.get("glasses", False), seed=idx + 3)
            self.sprite = self.doll.frame("idle", 0)
            self.doll_cache = {}
        elif self.type == "studio":
            self.studio = S.Studio(pal, spec.get("w", 800), spec.get("title", "CONTENT STUDIO"), spec.get("menu", []),
                                   spec.get("color", "primary"), spec.get("accent", "accent"),
                                   spec.get("keyboard", True))
            raw = core.finish(self.studio.base)
            self.sprite = core.stickerize(raw, border=12)
            self.st_off = ((self.sprite.width - raw.width) // 2, (self.sprite.height - raw.height) // 2)
            self.st_size = raw.size
        elif self.type == "machine":
            self.machine = S.Machine(pal, spec.get("w", 760), spec.get("title", "content machine"),
                                     spec.get("color", "primary"), spec.get("accent", "secondary"))
            self.sprite = self.machine.body
        elif self.type == "confetti":
            self.sprite = None
            rng = random.Random(idx)
            kinds = spec.get("kinds", ["heart", "star", "sparkle", "dot"])
            colors = spec.get("colors", ["primary", "secondary", "accent"])
            self.parts = []
            pieces = {}
            for i in range(spec.get("count", 26)):
                k = (rng.choice(kinds), rng.choice(colors), rng.choice([50, 64, 80]))
                if k not in pieces:
                    pieces[k] = S.shape(pal, k[0], k[2], k[1])
                ang = rng.uniform(-math.pi, 0)
                spd = rng.uniform(700, 1500)
                self.parts.append(dict(img=pieces[k], vx=math.cos(ang) * spd, vy=math.sin(ang) * spd,
                                       rot=rng.uniform(-200, 200), r0=rng.uniform(0, 360)))
        else:
            self.sprite = build_sprite(spec, pal)

    def events(self):
        """SFX events this element triggers."""
        ev = []
        sfx = self.s.get("sfx", "auto")
        if sfx is False or sfx == "none":
            return ev
        kind = IN_SFX.get(self.s.get("in", "pop")) if sfx == "auto" else sfx
        if self.type == "confetti":
            kind = "sparkle" if sfx == "auto" else sfx
        if kind:
            ev.append({"t": self.t0 + 0.02, "kind": kind, "vol": self.s.get("sfx_vol", 1.0)})
        if self.type == "studio":
            for i, st in enumerate(self.s.get("steps", [])):
                if i > 0:
                    ev.append({"t": self.scene_t0 + st["t"], "kind": "pop", "vol": .6})
                c = st.get("content", {})
                if c.get("kind") == "list":
                    for k in range(1, len(c.get("items", []))):
                        ev.append({"t": self.scene_t0 + st["t"] + k * c.get("gap", .35), "kind": "pop", "vol": .5})
                    if c.get("highlight_at") is not None:
                        ev.append({"t": self.scene_t0 + st["t"] + c["highlight_at"], "kind": "ding", "vol": .7})
            for c in self.s.get("click", []):
                ev.append({"t": self.scene_t0 + c, "kind": "click", "vol": 1.0})
        if self.type == "machine":
            sc = self.s.get("screen")
            if sc:
                a, b = self.scene_t0 + sc.get("start", 0.5), self.scene_t0 + sc.get("end", 2.0)
                t = a
                while t < b:
                    ev.append({"t": t, "kind": "click", "vol": .8}); t += 0.075
            for w in self.s.get("shake", []):
                ev.append({"t": self.scene_t0 + w[0], "kind": "shake"})
            for p in self.s.get("press", []):
                ev.append({"t": self.scene_t0 + p, "kind": "ding"})
        return ev

    # ---- per-frame
    def draw(self, frame, t, W, H):
        if t < self.t0 or t > self.t1:
            return
        s = self.s
        stop = s.get("stop", self.stop_default)
        if stop:
            t = self.t0 + math.floor((t - self.t0) * stop) / stop
        lt = t - self.t0
        x, y = self.at
        scale, rot, alpha, sx, sy = s.get("scale", 1.0), s.get("rotate", 0.0), 1.0, 1.0, 1.0

        if self.type == "confetti":
            for p in self.parts:
                px = x + p["vx"] * lt
                py = y + p["vy"] * lt + 1400 * lt * lt
                a = clamp(1 - (lt - 1.2) / 0.6)
                img = transform(p["img"], 1.0, p["r0"] + p["rot"] * lt, a)
                paste_center(frame, img, px, py)
            return

        # in
        kind_in = s.get("in", "pop")
        din = s.get("in_dur", 0.5)
        p = clamp(lt / din) if din > 0 else 1
        if kind_in == "pop":
            scale *= max(0, ease_out_back(p, 2.2)); alpha *= clamp(p * 4)
        elif kind_in == "fade":
            alpha *= ease_out_cubic(p)
        elif kind_in.startswith("slide-"):
            e = ease_out_back(p, 1.2)
            d = kind_in[6:]
            dist = s.get("distance", 900)
            if d == "left": x -= dist * (1 - e)
            if d == "right": x += dist * (1 - e)
            if d == "up": y += dist * (1 - e)
            if d == "down": y -= dist * (1 - e)
        elif kind_in == "drop":
            y -= s.get("distance", 1200) * (1 - ease_out_bounce(p))
        elif kind_in == "eject":
            fx, fy = s.get("from", [x, y + 300])
            e = ease_out_back(p, 1.6)
            x, y = lerp(fx, x, e), lerp(fy, y, e)
            scale *= lerp(0.25, 1, ease_out_cubic(p))
            rot += (1 - ease_out_cubic(p)) * s.get("spin", 25)
        elif kind_in == "spin":
            scale *= ease_out_back(p, 1.6); rot += (1 - ease_out_cubic(p)) * -200
        elif kind_in == "stamp":
            e = ease_out_cubic(p)
            scale *= lerp(2.2, 1, e); alpha *= clamp(p * 3)
        # squash & stretch right after landing
        if kind_in in ("drop", "pop", "stamp") and 0.55 < lt / max(din, 1e-3) < 1.3:
            q = (lt / din - 0.55) / 0.75
            k = math.sin(q * math.pi) * 0.06
            sx, sy = 1 + k, 1 - k

        # out
        kind_out = s.get("out", "pop" if s.get("end") is not None else "none")
        dout = s.get("out_dur", 0.3)
        if kind_out != "none" and t > self.t1 - dout:
            q = clamp((self.t1 - t) / dout)
            if kind_out == "pop":
                scale *= ease_in_cubic(q) if q < 1 else 1; alpha *= clamp(q * 3)
            elif kind_out == "fade":
                alpha *= q
            elif kind_out.startswith("slide-"):
                d = kind_out[6:]; e = 1 - q
                dist = s.get("distance", 900) * ease_in_cubic(e)
                if d == "left": x -= dist
                if d == "right": x += dist
                if d == "up": y -= dist
                if d == "down": y += dist

        # idle
        idle = s.get("idle", "none")
        amp = s.get("idle_amp", 1.0)
        ph = self.phase
        if idle == "bob":
            y += math.sin(t * 2 * math.pi * 0.9 + ph) * 10 * amp
        elif idle == "wiggle":
            rot += math.sin(t * 2 * math.pi * 1.3 + ph) * 3.5 * amp
        elif idle == "pulse":
            scale *= 1 + 0.035 * amp * math.sin(t * 2 * math.pi * 1.6 + ph)
        elif idle == "float":
            y += math.sin(t * 2 * math.pi * 0.6 + ph) * 16 * amp
            rot += math.sin(t * 2 * math.pi * 0.45 + ph) * 2.5 * amp
        elif idle == "spin":
            rot += lt * 40 * amp
        elif idle == "boil":  # hand-moved paper: a small new offset every step
            k = int(lt * (stop or 8)) + int(ph * 10)
            rr = random.Random(k)
            x += rr.uniform(-4, 4) * amp; y += rr.uniform(-4, 4) * amp; rot += rr.uniform(-2.2, 2.2) * amp

        sprite = self.sprite
        if self.type == "paperdoll":
            local = t - self.scene_t0
            mot = s.get("motion", "idle")
            if isinstance(mot, list):  # [[t, "walk"], [2.0, "wave"], ...]
                cur = mot[0][1]
                for k in mot:
                    if k[0] <= local:
                        cur = k[1]
                mot = cur
            steps = s.get("steps", 12)
            q = math.floor(local * steps) / steps if steps else round(local, 3)
            key = (mot, q)
            if key not in self.doll_cache:
                if len(self.doll_cache) > 400:
                    self.doll_cache.clear()
                self.doll_cache[key] = self.doll.frame(mot, q, 0, s.get("flip", False))
            sprite = self.doll_cache[key]
            path = s.get("path")  # [[t, x, y], ...] scene-relative times, pixel positions
            if path:
                if local <= path[0][0]:
                    x, y = path[0][1], path[0][2]
                elif local >= path[-1][0]:
                    x, y = path[-1][1], path[-1][2]
                else:
                    for a, b in zip(path, path[1:]):
                        if a[0] <= local <= b[0]:
                            e = (local - a[0]) / max(1e-3, b[0] - a[0])
                            x, y = lerp(a[1], b[1], e), lerp(a[2], b[2], e)
        if self.type == "studio":
            sprite = self.studio_frame(t)
        if self.type == "machine":
            sprite = self.machine_frame(t)
            for w in s.get("shake", []):
                a, b = self.scene_t0 + w[0], self.scene_t0 + w[1]
                if a <= t <= b:
                    k = math.sin((t - a) / (b - a) * math.pi)
                    x += math.sin(t * 90) * 14 * k
                    rot += math.sin(t * 70) * 2.2 * k
            for pt in s.get("press", []):
                dt = t - (self.scene_t0 + pt)
                if 0 <= dt < 0.25:
                    scale *= 1 - 0.04 * math.sin(dt / 0.25 * math.pi)
        img = transform(sprite, scale, rot, alpha, sx, sy)
        paste_center(frame, img, x, y)

    def studio_frame(self, t):
        local = t - self.scene_t0
        steps = self.s.get("steps", [{"t": 0}])
        step = steps[0]
        for st in steps:
            if st["t"] <= local:
                step = st
        cur = None
        keys = self.s.get("cursor", [])
        if keys:
            rw, rh = self.st_size
            if local <= keys[0][0]:
                cx, cy = keys[0][1], keys[0][2]
            elif local >= keys[-1][0]:
                cx, cy = keys[-1][1], keys[-1][2]
            else:
                for a, b in zip(keys, keys[1:]):
                    if a[0] <= local <= b[0]:
                        e = ease_in_out((local - a[0]) / max(1e-3, b[0] - a[0]))
                        cx, cy = lerp(a[1], b[1], e), lerp(a[2], b[2], e)
            cur = (cx * rw, cy * rh)
        click = 0.0
        for c in self.s.get("click", []):
            if 0 <= local - c < 0.25:
                click = (local - c) / 0.25
        fr = self.studio.frame(step, local - step["t"], cur, click)
        out = self.sprite.copy()
        out.alpha_composite(fr, self.st_off)
        return out

    def machine_frame(self, t):
        m = self.machine
        sc = self.s.get("screen")
        if not sc:
            return m.body
        a, b = self.scene_t0 + sc.get("start", 0.5), self.scene_t0 + sc.get("end", 2.0)
        prog = clamp((t - a) / max(0.01, b - a))
        hl = None
        if sc.get("highlight_at") is not None and t >= self.scene_t0 + sc["highlight_at"]:
            hl = sc.get("highlight_line", 0)
        cur = int(t * 2.5) % 2 == 0
        lines = sc.get("lines", [])
        n = int(round(sum(len(l) for l in lines) * prog))
        key = (n, cur, hl)
        if key not in self.cache:
            layer = m.screen_layer(lines, prog, sc.get("size", 44), True, t, hl)
            body = m.body.copy()
            ox, oy = m.off
            body.alpha_composite(layer, (int(ox + m.screen[0]), int(oy + m.screen[1])))
            self.cache = {key: body}
        return self.cache[key]


# ------------------------------------------------------------------ transitions
def transition(frame, kind, p, pal, W, H):
    """p: 0..1 over the transition; fully covered at 0.5."""
    if kind in (None, "cut"):
        return
    d = ImageDraw.Draw(frame)
    colors = [col(pal, "primary"), col(pal, "secondary"), col(pal, "accent")]
    if kind == "wipe":
        n = 3
        for i in range(n):
            q = clamp((p - i * 0.08) / 0.76)
            e = ease_in_out(q)
            # band moves from left (-W) to right (+W); covering at e=.5
            x0 = lerp(-W * 1.3, W * 1.3, e)
            bh = H / n
            y0 = i * bh
            d.polygon([(x0 - W * .65, y0), (x0 + W * .65, y0), (x0 + W * .5, y0 + bh + 2), (x0 - W * .8, y0 + bh + 2)],
                      fill=colors[i % 3])
    elif kind == "circle":
        r = math.sin(p * math.pi) * math.hypot(W, H) * 0.6
        d.ellipse([W / 2 - r, H / 2 - r, W / 2 + r, H / 2 + r], fill=colors[0])


# ------------------------------------------------------------------ build
def build(spec, spec_dir="."):
    """Return dict(render=fn(t)->RGBA frame, total, events, W, H, pal)."""
    st = spec.get("style", "pastel-pink")
    if st.endswith(".json") and not os.path.isabs(st):
        st = os.path.join(spec_dir, st)
    pal = load_palette(st)
    W, H = spec.get("size", [1080, 1920])
    import papercut
    papercut.set_theme(spec.get("paper_theme", "classic"))
    t0 = 0.0
    scenes, els = [], []
    idx = 0
    for sc in spec["scenes"]:
        dur = sc["duration"]
        bg = sc.get("background", {})
        if bg.get("kind") in ("mat", "crumpled", "swirl"):
            import papercut
            kw = {k: bg[k] for k in ("color", "line") if k in bg and bg.get("kind") == "swirl"}
            bgimg = papercut.BACKGROUNDS[bg["kind"]](W, H, seed=idx + 3, **kw)
        else:
            bgimg = S.background(pal, W, H, bg.get("kind", "stripes"), bg.get("band", "primary"),
                                 bg.get("band_y", 0.5), bg.get("band_h", 0.22), seed=idx + 3)
        scenes.append(dict(t0=t0, t1=t0 + dur, bg=bgimg, tr=sc.get("transition", "wipe" if t0 > 0 else "cut"),
                           zoom=sc.get("zoom", 0.03)))
        for e in sc.get("elements", []):
            if e.get("type") == "image" and not os.path.isabs(e["path"]):
                e["path"] = os.path.join(spec_dir, e["path"])
            if e.get("type") == "paperdoll" and e.get("face") and not os.path.isabs(e["face"]):
                e["face"] = os.path.join(spec_dir, e["face"])
            elif e.get("face") and not os.path.isabs(e["face"]):
                e["face"] = os.path.join(spec_dir, e["face"])
            for st in e.get("steps", []):
                c = st.get("content", {})
                if c.get("image") and not os.path.isabs(c["image"]):
                    c["image"] = os.path.join(spec_dir, c["image"])
            els.append((len(scenes) - 1, El(e, pal, t0, dur, idx, W, H, sc.get("stop", spec.get("stop", 0)))))
            idx += 1
        t0 += dur
    total = t0

    def render_frame(t):
        si = 0
        for i, s_ in enumerate(scenes):
            if s_["t0"] <= t:
                si = i
        sc = scenes[si]
        frame = sc["bg"].copy()
        for (i, e) in els:
            if i == si:
                e.draw(frame, t, W, H)
        z = sc["zoom"]
        if z:
            k = 1 + z * ease_in_out(clamp((t - sc["t0"]) / (sc["t1"] - sc["t0"])))
            cw, ch = W / k, H / k
            frame = frame.crop((int((W - cw) / 2), int((H - ch) / 2), int((W + cw) / 2), int((H + ch) / 2))).resize(
                (W, H), Image.BILINEAR)
        TD = 0.55
        for j, s_ in enumerate(scenes):
            if j == 0 or s_["tr"] in (None, "cut"):
                continue
            b = s_["t0"]
            if b - TD / 2 <= t <= b + TD / 2:
                transition(frame, s_["tr"], (t - (b - TD / 2)) / TD, pal, W, H)
        return frame

    events = []
    for _, e in els:
        events += e.events()
    for ev in spec.get("sfx", []):
        events.append(ev)
    for s_ in scenes[1:]:
        if s_["tr"] not in (None, "cut"):
            events.append({"t": s_["t0"] - 0.25, "kind": "whoosh", "vol": 0.8})
    return dict(render=render_frame, total=total, events=events, W=W, H=H, pal=pal)


def encode(frames_fn, n, fps, size, out, wav):
    tmp = tempfile.mkdtemp()
    silent = os.path.join(tmp, "v.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                           f"{size[0]}x{size[1]}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset",
                           "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
    st = time.time()
    for i in range(n):
        ff.stdin.write(frames_fn(i).tobytes())
        if i % (fps * 2) == 0:
            print(f"frame {i}/{n}  {time.time() - st:.0f}s", flush=True)
    ff.stdin.close(); ff.wait()
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", silent, "-i", wav, "-c:v", "copy", "-c:a", "aac", "-b:a",
                    "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    print("done", out, f"{time.time() - st:.0f}s")


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec"); ap.add_argument("out")
    ap.add_argument("--stills", default=None)
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--panel-only", dest="panel_only", action="store_true",
                    help="talking mode: export only the animated panel (MP4 + transparent MOV)")
    args = ap.parse_args()
    spec = json.load(open(args.spec, encoding="utf-8"))
    spec_dir = os.path.dirname(os.path.abspath(args.spec))
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    if "talking" in spec:
        import talking
        return talking.run(spec, spec_dir, args)
    B = build(spec, spec_dir)
    W, H, total = B["W"], B["H"], B["total"]
    fps = 15 if args.preview else spec.get("fps", 30)
    if args.stills:
        base = os.path.splitext(args.out)[0]
        for s in args.stills.split(","):
            tt = float(s)
            B["render"](tt).convert("RGB").save(f"{base}_still_{tt:05.2f}.png")
            print("still", tt)
        return
    tmp = tempfile.mkdtemp()
    wav = os.path.join(tmp, "a.wav")
    m = spec.get("music", {})
    audio.render(total, B["events"], wav, m.get("bpm", 104), m.get("mood", "cute"), m.get("volume", 0.7),
                 m.get("seed", 7))
    size = (W // 2, H // 2) if args.preview else (W, H)

    def fr(i):
        f = B["render"](i / fps).convert("RGB")
        return f.resize(size, Image.BILINEAR) if args.preview else f
    encode(fr, int(round(total * fps)), fps, size, args.out, wav)


if __name__ == "__main__":
    main()
