#!/usr/bin/env python3
"""Vietnamese speech-to-text with word timestamps (offline, sherpa-onnx zipformer).

  python3 engine/transcribe.py video_or_audio out_words.json

Prints the transcript as lines "start-end  text" so you can choose cuts, and writes
[{"w": word, "t": start_seconds}, ...] in ORIGINAL video time.
First run downloads ~70 MB from GitHub (k2-fsa/sherpa-onnx releases) into ~/.cache/psr/.
If the download is blocked, ask the user for their script and time it by hand instead.
"""
import json, os, subprocess, sys, tarfile, tempfile, urllib.request

MODEL = "sherpa-onnx-zipformer-vi-int8-2025-04-20"
URL = f"https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/{MODEL}.tar.bz2"
CACHE = os.path.expanduser("~/.cache/psr")

# Common mis-hearings of English marketing words in Vietnamese speech (lowercase, 1-3 words) -> fix.
# Add to this list when you see new ones.
FIXES = {
    "taoking hec": "talking head", "talking hec": "talking head", "toking hét": "talking head",
    "formart": "format", "formarch": "format", "formark": "format", "form max": "format", "form mát": "format",
    "fo mát": "format", "fork": "format", "pho mát": "format",
    "sloring": "storytelling", "story telling": "storytelling",
    "flod": "vlog", "vờ lóc": "vlog",
    "shtel mida": "social media", "sô sồ mê đi a": "social media",
    "con tần": "content", "côn tần": "content", "ti cốc": "TikTok", "tích tóc": "TikTok",
}


def fix_words(words):
    out, i = [], 0
    while i < len(words):
        for n in (3, 2, 1):
            key = " ".join(w["w"].lower() for w in words[i:i + n])
            if len(words[i:i + n]) == n and key in FIXES:
                rep = FIXES[key].split(" ")
                for k, r in enumerate(rep):
                    out.append({"w": r, "t": words[i + min(k, n - 1)]["t"]})
                i += n
                break
        else:
            out.append({"w": words[i]["w"].lower(), "t": words[i]["t"]})
            i += 1
    return out


def ensure_model():
    d = os.path.join(CACHE, MODEL)
    if os.path.exists(os.path.join(d, "tokens.txt")):
        return d
    os.makedirs(CACHE, exist_ok=True)
    tmp = os.path.join(CACHE, "m.tar.bz2")
    print("downloading ASR model...", flush=True)
    urllib.request.urlretrieve(URL, tmp)
    with tarfile.open(tmp) as t:
        t.extractall(CACHE)
    os.remove(tmp)
    return d


def fix_text(s):
    s = s.lower()
    for pat, rep in FIXES.items():
        s = re.sub(pat, rep, s)
    return s


def main():
    src, out = sys.argv[1], sys.argv[2]
    try:
        import sherpa_onnx, soundfile as sf, numpy as np
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--break-system-packages", "sherpa-onnx",
                        "soundfile"], check=True)
        import sherpa_onnx, soundfile as sf, numpy as np
    d = ensure_model()
    wav = tempfile.mktemp(suffix=".wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-vn", "-ac", "1", "-ar", "16000", wav], check=True)
    rec = sherpa_onnx.OfflineRecognizer.from_transducer(
        encoder=f"{d}/encoder-epoch-12-avg-8.int8.onnx", decoder=f"{d}/decoder-epoch-12-avg-8.onnx",
        joiner=f"{d}/joiner-epoch-12-avg-8.int8.onnx", tokens=f"{d}/tokens.txt", num_threads=2,
        decoding_method="modified_beam_search")
    a, sr = sf.read(wav, dtype="float32")
    e = np.convolve(a ** 2, np.ones(800), "same")
    words, i, step = [], 0, int(15 * sr)
    while i < len(a):
        j = min(len(a), i + step)
        if j < len(a):  # cut at the quietest point near the 15 s mark
            w0 = j - int(1.5 * sr)
            j = w0 + int(np.argmin(e[w0:j + int(1.5 * sr)]))
        s = rec.create_stream(); s.accept_waveform(sr, a[i:j]); rec.decode_stream(s)
        r = s.result
        for tk, t in zip(r.tokens, r.timestamps):
            if tk.startswith(" ") or not words or tk.startswith("▁"):
                words.append({"w": tk.strip(" ▁"), "t": round(i / sr + t, 2)})
            else:
                words[-1]["w"] += tk
        i = j
    words = fix_words(words)
    json.dump(words, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    # readable lines (break at pauses > 0.45 s)
    line, start = [], None
    for k, w in enumerate(words):
        if start is None:
            start = w["t"]
        line.append(w["w"])
        nxt = words[k + 1]["t"] if k + 1 < len(words) else None
        if nxt is None or nxt - w["t"] > 0.75 or len(line) > 14:
            print(f"{start:6.2f}-{(nxt or w['t'] + .4):6.2f}  {' '.join(line)}")
            line, start = [], None


if __name__ == "__main__":
    main()
