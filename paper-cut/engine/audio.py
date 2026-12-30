"""Original music bed + SFX, synthesised with numpy (no samples, no downloads, no licence issues)."""
import wave
import numpy as np

SR = 44100
NOTE = {n: i for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}


def hz(name, octave):
    return 440.0 * 2 ** ((NOTE[name] + 12 * (octave + 1) - 69) / 12)


def env(n, a=0.005, decay=0.35):
    t = np.arange(n) / SR
    e = np.exp(-t / decay)
    at = int(a * SR)
    if at > 0:
        e[:at] *= np.linspace(0, 1, at)
    return e


def keys(f, dur, vol=0.2, decay=0.6):
    """Soft electric-piano-ish tone."""
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 3) \
        + 0.12 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t * 6)
    return vol * s * env(n, 0.006, decay)


def pluck(f, dur=0.35, vol=0.18):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) * 0.8 + 0.3 * np.sin(2 * np.pi * f * 2 * t)
    return vol * s * env(n, 0.002, 0.12)


def add(buf, sig, at):
    i = int(at * SR)
    if i >= len(buf):
        return
    j = min(len(buf), i + len(sig))
    buf[i:j] += sig[:j - i]


PROGS = {
    "cute": [("C", "E", "G", "B"), ("A", "C", "E", "G"), ("F", "A", "C", "E"), ("G", "B", "D", "F")],
    "dreamy": [("F", "A", "C", "E"), ("E", "G", "B", "D"), ("D", "F", "A", "C"), ("C", "E", "G", "B")],
    "bright": [("C", "E", "G", "C"), ("G", "B", "D", "G"), ("A", "C", "E", "A"), ("F", "A", "C", "F")],
}


def music(duration, bpm=104, mood="cute", seed=7, vol=1.0):
    rng = np.random.default_rng(seed)
    buf = np.zeros(int((duration + 2) * SR))
    beat = 60 / bpm
    bar = beat * 4
    prog = PROGS.get(mood, PROGS["cute"])
    scale = ["C", "D", "E", "G", "A"]
    nbars = int(np.ceil(duration / bar)) + 1
    for b in range(nbars):
        ch = prog[b % len(prog)]
        t0 = b * bar
        # chord stabs on 1 and 2.5 (bouncy)
        for off, v in ((0, .11), (beat * 1.5, .07), (beat * 2.5, .08)):
            for k, nn in enumerate(ch):
                add(buf, keys(hz(nn, 4 if k else 4), beat * 1.4, v, 0.4), t0 + off)
        # bass
        add(buf, keys(hz(ch[0], 2), beat * 2, .22, .5), t0)
        add(buf, keys(hz(ch[0], 2), beat * 2, .16, .4), t0 + beat * 2)
        # kick / hat
        for q in range(4):
            tt = t0 + q * beat
            n = int(0.18 * SR); tk = np.arange(n) / SR
            kick = np.sin(2 * np.pi * (50 + 90 * np.exp(-tk * 30)) * tk) * np.exp(-tk * 14) * .28
            if q in (0, 2):
                add(buf, kick, tt)
            hat = rng.normal(0, 1, int(.04 * SR)) * env(int(.04 * SR), .001, .012) * .05
            add(buf, hat, tt + beat / 2)
            if q in (1, 3):  # soft snap
                sn = rng.normal(0, 1, int(.12 * SR)) * env(int(.12 * SR), .001, .04) * .07
                add(buf, sn, tt)
        # melody plucks
        for s8 in range(8):
            if rng.random() < .55:
                nn = scale[rng.integers(0, len(scale))]
                add(buf, pluck(hz(nn, 5), .3, .07), t0 + s8 * beat / 2)
    # simple lowpass smoothing + fade
    k = np.ones(3) / 3
    buf = np.convolve(buf, k, mode="same")
    n = int(duration * SR)
    buf = buf[:n]
    fade = int(0.8 * SR)
    buf[-fade:] *= np.linspace(1, 0, fade)
    buf[:int(.05 * SR)] *= np.linspace(0, 1, int(.05 * SR))
    return buf * vol


def sfx(kind, rng):
    if kind == "pop":
        n = int(.12 * SR); t = np.arange(n) / SR
        f = 900 * np.exp(-t * 18) + 300
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 28) * .45
    if kind == "boing":
        n = int(.35 * SR); t = np.arange(n) / SR
        f = 220 + 160 * np.sin(t * 40) * np.exp(-t * 6)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7) * .35
    if kind == "whoosh":
        n = int(.4 * SR); t = np.arange(n) / SR
        noise = rng.normal(0, 1, n)
        # moving one-pole lowpass
        out = np.zeros(n); y = 0
        for i in range(n):
            a = .02 + .25 * np.sin(np.pi * i / n)
            y += a * (noise[i] - y); out[i] = y
        return out * np.sin(np.pi * t / t[-1]) * .5
    if kind == "click":
        n = int(.03 * SR)
        return rng.normal(0, 1, n) * env(n, .0005, .006) * .25
    if kind == "ding":
        n = int(.9 * SR); t = np.arange(n) / SR
        s = sum(a * np.sin(2 * np.pi * f * t) for f, a in ((1318.5, 1), (2637, .4), (3955, .15)))
        return s * np.exp(-t * 4) * .22
    if kind == "sparkle":
        out = np.zeros(int(.6 * SR))
        for i, f in enumerate((1568, 1976, 2349, 3136)):
            add(out, pluck(f, .3, .12), i * .06)
        return out
    if kind == "shake":
        n = int(.5 * SR); t = np.arange(n) / SR
        return np.sin(2 * np.pi * 70 * t) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 18 * t))) * .18 * np.exp(-t * 2)
    if kind == "swoosh-up":
        n = int(.3 * SR); t = np.arange(n) / SR
        f = 300 + 1500 * t / t[-1]
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / t[-1]) * .15
    return np.zeros(1)


def read_wav_mono(path, duration):
    """Read a 16-bit wav (any rate is resampled by ffmpeg beforehand to 44.1 kHz mono)."""
    with wave.open(path) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64) / 32768
    n = int(duration * SR)
    out = np.zeros(n); out[:min(n, len(a))] = a[:n]
    return out


def render(duration, events, path, bpm=104, mood="cute", music_vol=0.7, seed=7, voice=None, sfx_vol=1.0):
    """voice: optional mono float array at SR (the speaker). Music is ducked under it."""
    rng = np.random.default_rng(seed)
    mix = music(duration, bpm, mood, seed) * music_vol
    fx = np.zeros_like(mix)
    for ev in events:
        add(fx, sfx(ev["kind"], rng) * ev.get("vol", 1.0) * sfx_vol, ev["t"])
    out = mix + fx
    if voice is not None:
        v = voice[:len(out)]
        pk = np.max(np.abs(v)) or 1
        v = v / pk * 0.9
        # duck music+sfx bed while the voice is loud
        envv = np.convolve(np.abs(v), np.ones(4410) / 4410, "same")
        duck = 1 - 0.55 * np.clip(envv / (np.percentile(envv, 90) + 1e-6), 0, 1)
        out[:len(v)] = out[:len(v)] * duck * 0.55 + v
    peak = np.max(np.abs(out)) or 1
    out = np.tanh(out / peak * 1.2) * 0.85
    pcm = (out * 32767).astype(np.int16)
    st = np.stack([pcm, pcm], axis=1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(st.tobytes())
