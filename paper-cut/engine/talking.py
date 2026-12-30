"""Talking-head + pastel panel layout (like 'creator below, animated sticker film above').

Called by reel.py when the spec has a "talking" block. See reference/spec.md, section Talking.
"""
import math, os, subprocess, sys, tempfile, time
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import core, audio
from core import col, font, text_w, line_h, ease_out_back, clamp
import reel


def edit_clip(src, cuts, speed, W, H, fps, out_mp4, out_wav):
    """Concatenate cuts from src (original seconds), speed up, scale to width W."""
    parts_v, parts_a, fc = [], [], []
    for i, (a, b) in enumerate(cuts):
        fc.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS[v{i}]")
        fc.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,"
                  f"afade=t=out:st={max(0, b - a - 0.03)}:d=0.03[a{i}]")
        parts_v.append(f"[v{i}]"); parts_a.append(f"[a{i}]")
    fc.append("".join(p for pair in zip(parts_v, parts_a) for p in pair) +
              f"concat=n={len(cuts)}:v=1:a=1[cv][ca]")
    fc.append(f"[cv]setpts=PTS/{speed},scale={W}:-2,fps={fps}[ov]")
    fc.append(f"[ca]atempo={speed},aresample=44100,pan=mono|c0=0.5*c0+0.5*c1[oa]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-filter_complex", ";".join(fc), "-map", "[ov]",
                    "-map", "[oa]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-c:a", "pcm_s16le",
                    out_mp4.replace(".mp4", ".mkv")], check=True)
    mkv = out_mp4.replace(".mp4", ".mkv")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mkv, "-vn", "-ac", "1", "-ar", "44100", out_wav], check=True)
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                         "csv=p=0", mkv]).decode().strip())
    vw, vh = [int(x) for x in subprocess.check_output(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of",
         "csv=p=0", mkv]).decode().strip().split(",")]
    return mkv, dur, (vw, vh)


def map_time(t, cuts, speed, with_seg=False):
    """Original-video time -> edited time (None if t is outside every cut)."""
    acc = 0.0
    for i, (a, b) in enumerate(cuts):
        if a - 0.05 <= t <= b - 0.05:
            r = (acc + max(0, t - a)) / speed
            return (r, i) if with_seg else r
        acc += b - a
    return (None, None) if with_seg else None


def caption_chunks(words, cuts, speed, n=3, max_gap=0.6):
    """Group mapped words into chunks of <= n words; each word keeps its own time (karaoke)."""
    mapped = []
    for w in words:
        t, seg = map_time(w["t"], cuts, speed, True)
        if t is not None:
            mapped.append(dict(w=w["w"], t=t, seg=seg))
    chunks, cur = [], []
    for k, w in enumerate(mapped):
        if cur and (len(cur) >= n or w["t"] - cur[-1]["t"] > max_gap or w["seg"] != cur[-1]["seg"]):
            chunks.append(cur); cur = []
        cur.append(w)
    if cur:
        chunks.append(cur)
    for i, c in enumerate(chunks):
        c_end = chunks[i + 1][0]["t"] if i + 1 < len(chunks) else c[-1]["t"] + 0.8
        for w in c:
            w["chunk_end"] = min(c_end, c[-1]["t"] + 0.9)
    return chunks


class Captions:
    def __init__(self, pal, chunks, cfg):
        self.pal, self.chunks, self.cfg = pal, chunks, cfg
        self.f = font(cfg.get("font", "heavy" if cfg.get("style") == "box" else "display"), cfg.get("size", 66))
        self.hl = set(x.lower() for x in cfg.get("highlight", []))
        self.cache = {}

    def sprite(self, ci, active):
        key = (ci, active)
        if key in self.cache:
            return self.cache[key]
        c = self.chunks[ci]
        f = self.f
        if self.cfg.get("style") == "box":  # paper-cut look: yellow box, dark bold text, active word orange
            import papercut
            words = [w["w"] for w in c]
            space = text_w(f, " ")
            widths = [text_w(f, w) for w in words]
            px, py = 26, 12
            W = int(sum(widths) + space * (len(words) - 1) + px * 2)
            H = int(line_h(f) + py * 2)
            img = core.canvas(W, H)
            d = ImageDraw.Draw(img)
            d.rectangle([0, 0, W, H], fill=papercut.C(self.cfg.get("box", "yellow")))
            x = px
            for k, w in enumerate(words):
                is_hl = w.lower().strip(".,!?") in self.hl
                fill = papercut.C(self.cfg.get("hl_color", "orange")) if (k == active and is_hl) else papercut.C("dark")
                d.text((x, py - 4), w, font=f, fill=fill)
                x += widths[k] + space
            img = core.shadow(img, (4, 8), 6, 90)
            self.cache[key] = img
            return img
        sw = max(5, self.cfg.get("size", 66) // 10)
        space = text_w(f, " ")
        widths = [text_w(f, w["w"]) for w in c]
        W = int(sum(widths) + space * (len(c) - 1) + sw * 2 + 20)
        H = int(line_h(f) + sw * 2 + 10)
        img = core.canvas(W, H)
        d = ImageDraw.Draw(img)
        x = sw + 10
        for k, w in enumerate(c):
            word = w["w"]
            is_hl = word.lower().strip(".,!?") in self.hl
            fill = col(self.pal, "accent") if (k == active or is_hl) else col(self.pal, "white")
            if k == active and is_hl:
                fill = col(self.pal, "secondary_dark")
            d.text((x, sw), word, font=f, fill=fill, stroke_width=sw, stroke_fill=col(self.pal, "ink"))
            x += widths[k] + space
        img = core.shadow(img, (0, 5), 6, 80)
        self.cache[key] = img
        return img

    def draw(self, frame, t):
        for ci, c in enumerate(self.chunks):
            if c[0]["t"] - 0.03 <= t < c[0]["chunk_end"]:
                active = max(k for k, w in enumerate(c) if w["t"] - 0.03 <= t)
                img = self.sprite(ci, active)
                p = clamp((t - c[0]["t"]) / 0.18)
                s = max(0.01, ease_out_back(p, 2.0))
                img = core.transform(img, s * self.cfg.get("scale", 1.0))
                core.paste_center(frame, img, self.cfg.get("x", frame.width / 2), self.cfg.get("y", 1600))
                return


def panel_chrome(w, h, radius, border, pal):
    """Rounded mask for the panel + white border/shadow layer drawn under it."""
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=255)
    pad = border + 40
    under = core.canvas(w + pad * 2, h + pad * 2)
    sh = core.canvas(*under.size)
    ImageDraw.Draw(sh).rounded_rectangle([pad - border, pad - border + 14, pad + w + border, pad + h + border + 14],
                                         radius=radius + border, fill=(60, 30, 50, 90))
    under.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    ImageDraw.Draw(under).rounded_rectangle([pad - border, pad - border, pad + w + border, pad + h + border],
                                            radius=radius + border, fill=col(pal, "white"))
    return mask, under, pad


def run(spec, spec_dir, args):
    tk = spec["talking"]
    W, H = spec.get("size", [1080, 1920])
    fps = 15 if args.preview else spec.get("fps", 30)
    src = tk["video"] if os.path.isabs(tk["video"]) else os.path.join(spec_dir, tk["video"])
    cuts = tk.get("cuts") or [[0, float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src]).decode())]]
    speed = tk.get("speed", 1.0)
    tmp = tempfile.mkdtemp()
    if tk.get("edited_clip"):  # an already cut clip (cuts/speed still map caption times)
        clip = tk["edited_clip"] if os.path.isabs(tk["edited_clip"]) else os.path.join(spec_dir, tk["edited_clip"])
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", clip, "-vn", "-ac", "1", "-ar", "44100",
                        os.path.join(tmp, "voice.wav")], check=True)
        dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                             "csv=p=0", clip]).decode().strip())
        vw, vh = [int(x) for x in subprocess.check_output(
            ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of",
             "csv=p=0", clip]).decode().strip().split(",")]
    elif tk.get("layout") == "cutout":
        # cache the edited clip next to the spec, keyed by cuts/speed/fps, so the slow person masks are reused
        import json as _j, hashlib
        sig = hashlib.md5(_j.dumps([src, cuts, speed, fps, W]).encode()).hexdigest()[:10]
        base = os.path.splitext(os.path.abspath(args.spec))[0]
        clip_path = f"{base}_edit_{sig}.mp4"
        if not os.path.exists(clip_path.replace(".mp4", ".mkv")):
            edit_clip(src, cuts, speed, W, H, fps, clip_path, os.path.join(tmp, "voice.wav"))
        clip = clip_path.replace(".mp4", ".mkv")
        if not tk.get("masks"):
            tk["masks"] = f"{base}_masks_{sig}.npy"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", clip, "-vn", "-ac", "1", "-ar", "44100",
                        os.path.join(tmp, "voice.wav")], check=True)
        dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                             "csv=p=0", clip]).decode().strip())
        vw, vh = [int(x) for x in subprocess.check_output(
            ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of",
             "csv=p=0", clip]).decode().strip().split(",")]
    else:
        clip, dur, (vw, vh) = edit_clip(src, cuts, speed, W, H, fps, os.path.join(tmp, "edit.mp4"),
                                        os.path.join(tmp, "voice.wav"))
    print(f"edited clip {dur:.2f}s")

    # panel animation (its own scenes, in panel pixel coordinates)
    if tk.get("layout") == "cutout":
        return run_cutout(spec, spec_dir, args, tk, clip, dur, vw, vh, cuts, speed, tmp, W, H, fps)
    pn = tk.get("panel", {})
    pw, ph = pn.get("w", 840), pn.get("h", 940)
    px, py = pn.get("x", (W - pw) // 2), pn.get("y", 60)
    pspec = dict(spec); pspec["size"] = [pw, ph]
    B = reel.build(pspec, spec_dir)
    pal = B["pal"]
    mask, under, pad = panel_chrome(pw, ph, pn.get("radius", 44), pn.get("border", 12), pal)

    words = tk.get("captions", {}).get("words", [])
    if isinstance(words, str):
        import json
        words = json.load(open(words if os.path.isabs(words) else os.path.join(spec_dir, words), encoding="utf-8"))
    cap = None
    if words:
        ccfg = tk.get("captions", {})
        cap = Captions(pal, caption_chunks(words, cuts, speed, ccfg.get("chunk", 3)), ccfg)

    shift = tk.get("shift_y", 520)
    pscale = tk.get("person_scale", 1.0)
    fill_kind = tk.get("top_fill", "mirror")  # mirror | paper | blur

    def compose(person, t):
        frame = Image.new("RGBA", (W, H), col(pal, "paper"))
        pimg = person
        if abs(pscale - 1) > 1e-3:
            pimg = pimg.resize((int(vw * pscale), int(vh * pscale)), Image.BILINEAR)
        ox = (W - pimg.width) // 2
        if shift > 0 and fill_kind in ("mirror", "blur"):
            top = pimg.crop((0, 0, pimg.width, min(shift, pimg.height)))
            top = top.transpose(Image.FLIP_TOP_BOTTOM).filter(ImageFilter.GaussianBlur(10))
            frame.paste(top, (ox, shift - top.height))
        frame.paste(pimg, (ox, shift))
        frame = frame.convert("RGBA")
        frame.alpha_composite(under, (px - pad, py - pad))
        tt = min(t, B["total"] - 1e-3)
        pf = B["render"](tt).convert("RGBA")
        frame.paste(pf, (px, py), mask)
        if cap:
            cap.draw(frame, t)
        return frame

    total = dur
    if getattr(args, "panel_only", False):
        return panel_only(B, under, mask, pad, pw, ph, total, fps, args, tmp, spec, pal)
    if args.stills:
        base = os.path.splitext(args.out)[0]
        ts = [float(s) for s in args.stills.split(",")]
        for t in ts:
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", clip, "-frames:v", "1",
                            os.path.join(tmp, "p.png")], check=True)
            compose(Image.open(os.path.join(tmp, "p.png")).convert("RGB"), t).convert("RGB").save(
                f"{base}_still_{t:05.2f}.png")
            print("still", t)
        return

    # audio: voice + quiet music bed + panel sfx
    m = spec.get("music", {})
    wav = os.path.join(tmp, "mix.wav")
    voice = audio.read_wav_mono(os.path.join(tmp, "voice.wav"), total)
    audio.render(total, B["events"], wav, m.get("bpm", 104), m.get("mood", "cute"), m.get("volume", 0.35),
                 m.get("seed", 7), voice=voice, sfx_vol=m.get("sfx_volume", 0.6))

    # read person frames
    rd = subprocess.Popen(["ffmpeg", "-v", "error", "-i", clip, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                          stdout=subprocess.PIPE)
    fsz = vw * vh * 3
    n = int(math.floor(total * fps))
    last = [None]

    def frame_fn(i):
        buf = rd.stdout.read(fsz)
        if len(buf) == fsz:
            last[0] = Image.frombytes("RGB", (vw, vh), buf)
        f = compose(last[0], i / fps).convert("RGB")
        return f.resize((W // 2, H // 2), Image.BILINEAR) if args.preview else f

    size = (W // 2, H // 2) if args.preview else (W, H)
    reel.encode(frame_fn, n, fps, size, args.out, wav)
    rd.kill()


def panel_only(B, under, mask, pad, pw, ph, total, fps, args, tmp, spec, pal):
    """Export just the animated panel: MP4 (with voice + music + SFX, on paper colour) and
    a transparent MOV (ProRes 4444, SFX only) to lay over any video in CapCut/Premiere."""
    b = 16  # keep the white border, trim most of the shadow
    x0, y0 = pad - b, pad - b
    W2, H2 = pw + 2 * b, ph + 2 * b + 14
    W2 += W2 % 2; H2 += H2 % 2
    m = spec.get("music", {})
    voice = audio.read_wav_mono(os.path.join(tmp, "voice.wav"), total)
    wav = os.path.join(tmp, "mix.wav")
    audio.render(total, B["events"], wav, m.get("bpm", 104), m.get("mood", "cute"), m.get("volume", 0.35),
                 m.get("seed", 7), voice=voice, sfx_vol=m.get("sfx_volume", 0.6))
    wav_fx = os.path.join(tmp, "fx.wav")
    audio.render(total, B["events"], wav_fx, m.get("bpm", 104), m.get("mood", "cute"), m.get("volume", 0.35),
                 m.get("seed", 7), sfx_vol=m.get("sfx_volume", 0.6))
    n = int(total * fps)

    def rgba(i):
        layer = core.canvas(W2, H2)
        layer.alpha_composite(under.crop((x0, y0, x0 + W2, y0 + H2)))
        pf = B["render"](min(i / fps, B["total"] - 1e-3)).convert("RGBA")
        layer.paste(pf, (b, b), mask)
        return layer
    base = os.path.splitext(args.out)[0]
    paper = col(pal, "paper")

    def rgb(i):
        f = Image.new("RGBA", (W2, H2), paper)
        f.alpha_composite(rgba(i))
        return f.convert("RGB")
    reel.encode(rgb, n, fps, (W2, H2), base + ".mp4", wav)
    # transparent version
    mov = base + "_transparent.mov"
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W2}x{H2}",
                           "-r", str(fps), "-i", "-", "-i", wav_fx, "-c:v", "prores_ks", "-profile:v", "4444",
                           "-pix_fmt", "yuva444p10le", "-c:a", "pcm_s16le", "-shortest", mov], stdin=subprocess.PIPE)
    for i in range(n):
        ff.stdin.write(rgba(i).tobytes())
    ff.stdin.close(); ff.wait()
    print("done", mov)


# ------------------------------------------------------------------ paper-cut layout: speaker cut out of the frame
class Person:
    """Speaker cut-out with a white paper edge, from per-frame masks (cutout_masks.py)."""

    def __init__(self, masks, vw, vh, cut_y=0.74, border=14):
        self.masks, self.vw, self.vh = masks, vw, vh
        self.cut_y, self.border = cut_y, border

    def sprite(self, rgb, i):
        m = self.masks[min(i, len(self.masks) - 1)]
        mh, mw = m.shape
        a = Image.fromarray(m)
        cut = int(mh * self.cut_y)
        arr = np.array(a); arr[cut:] = 0
        a = Image.fromarray(arr)
        k = max(3, int(self.border * mw / self.vw) * 2 + 1)
        edge = a.point(lambda v: 255 if v > 100 else 0).filter(ImageFilter.MaxFilter(k if k <= 15 else 15))
        edge = edge.filter(ImageFilter.GaussianBlur(1.2)).point(lambda v: 255 if v > 110 else 0)
        A = a.resize((self.vw, self.vh), Image.BILINEAR).filter(ImageFilter.GaussianBlur(1.2))
        E = edge.resize((self.vw, self.vh), Image.BILINEAR).filter(ImageFilter.GaussianBlur(1.0))
        bb = E.getbbox() or (0, 0, self.vw, self.vh)
        body = rgb.convert("RGBA"); body.putalpha(A)
        out = Image.new("RGBA", (self.vw, self.vh), (255, 255, 255, 0))
        white = Image.new("RGBA", (self.vw, self.vh), (255, 255, 255, 255)); white.putalpha(E)
        sh = Image.new("RGBA", (self.vw, self.vh), (30, 20, 10, 255))
        sh.putalpha(E.point(lambda v: v * 90 // 255).filter(ImageFilter.GaussianBlur(10)))
        out.alpha_composite(sh, (8, 14)); out.alpha_composite(white); out.alpha_composite(body)
        return out.crop(bb)


def run_cutout(spec, spec_dir, args, tk, clip, dur, vw, vh, cuts, speed, tmp, W, H, fps):
    B = reel.build(spec, spec_dir)
    pal = B["pal"]
    mp = tk.get("masks")
    mp = mp if (mp and os.path.isabs(mp)) else os.path.join(spec_dir, mp or "masks.npy")
    if not os.path.exists(mp):
        print("computing person masks (several minutes)...", flush=True)
        subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "cutout_masks.py"),
                        clip, mp], check=True)
    masks = np.load(mp, mmap_mode="r")
    pc = tk.get("person", {})
    person = Person(masks, vw, vh, pc.get("cut_y", 0.74), pc.get("border", 14))
    keys = tk.get("person_keys") or [[0, pc.get("x", W / 2), pc.get("bottom", H), pc.get("scale", 0.6)]]
    words = tk.get("captions", {}).get("words", [])
    if isinstance(words, str):
        import json
        words = json.load(open(words if os.path.isabs(words) else os.path.join(spec_dir, words), encoding="utf-8"))
    ccfg = tk.get("captions", {})
    cap = Captions(pal, caption_chunks(words, cuts, speed, ccfg.get("chunk", 4)), ccfg) if words else None
    src_fps = fps

    def key_at(t):
        k = keys[0]
        for kk in keys:
            if kk[0] <= t:
                k = kk
        return k

    def compose(rgb, i, t):
        frame = B["render"](min(t, B["total"] - 1e-3)).convert("RGBA")
        kk = key_at(t)
        _, x, bottom, sc = kk[:4]
        if cap and len(kk) > 4:
            cap.cfg["y"] = kk[4]
        p = person.sprite(rgb, i)
        if abs(sc - 1) > 1e-3:
            p = p.resize((max(1, int(p.width * sc)), max(1, int(p.height * sc))), Image.BILINEAR)
        frame.alpha_composite(p, (int(x - p.width / 2), int(bottom - p.height)))
        if cap:
            cap.draw(frame, t)
        return frame

    if args.stills:
        base = os.path.splitext(args.out)[0]
        for s_ in args.stills.split(","):
            t = float(s_)
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", clip, "-frames:v", "1",
                            os.path.join(tmp, "p.png")], check=True)
            compose(Image.open(os.path.join(tmp, "p.png")).convert("RGB"), int(round(t * src_fps)), t).convert(
                "RGB").save(f"{base}_still_{t:05.2f}.png")
            print("still", t)
        return
    m = spec.get("music", {})
    wav = os.path.join(tmp, "mix.wav")
    voice = audio.read_wav_mono(os.path.join(tmp, "voice.wav"), dur)
    audio.render(dur, B["events"], wav, m.get("bpm", 104), m.get("mood", "cute"), m.get("volume", 0.3),
                 m.get("seed", 7), voice=voice, sfx_vol=m.get("sfx_volume", 0.6))
    rd = subprocess.Popen(["ffmpeg", "-v", "error", "-i", clip, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                          stdout=subprocess.PIPE)
    fsz = vw * vh * 3
    last = [None]

    def frame_fn(i):
        buf = rd.stdout.read(fsz)
        if len(buf) == fsz:
            last[0] = Image.frombytes("RGB", (vw, vh), buf)
        f = compose(last[0], i, i / fps).convert("RGB")
        return f.resize((W // 2, H // 2), Image.BILINEAR) if args.preview else f
    size = (W // 2, H // 2) if args.preview else (W, H)
    reel.encode(frame_fn, int(math.floor(dur * fps)), fps, size, args.out, wav)
    rd.kill()
