import math
import random
import struct
import wave
from pathlib import Path


SAMPLE_RATE = 44_100
DURATION = 20
BPM = 108
ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "public" / "audio" / "music" / "bright-learning-bed.wav"
random.seed(20260812)


def tone(frequency: float, time: float) -> float:
    return math.sin(2 * math.pi * frequency * time)


def main() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    beat = 60 / BPM
    chords = [
        (261.63, 329.63, 392.00),
        (196.00, 246.94, 293.66),
        (220.00, 261.63, 329.63),
        (174.61, 220.00, 261.63),
    ]
    melody = [659.25, 783.99, 880.00, 783.99, 659.25, 587.33, 523.25, 587.33]
    frames: list[float] = []

    for index in range(SAMPLE_RATE * DURATION):
        time = index / SAMPLE_RATE
        beat_index = int(time / beat)
        beat_phase = (time % beat) / beat
        chord = chords[(beat_index // 4) % len(chords)]

        pad = sum(tone(freq, time) + 0.25 * tone(freq * 2, time) for freq in chord) / 3
        pad *= 0.13 * (0.75 + 0.25 * math.sin(math.pi * beat_phase))

        note = melody[beat_index % len(melody)]
        pluck_envelope = math.exp(-5.2 * beat_phase)
        pluck = (tone(note, time) + 0.35 * tone(note * 2, time)) * pluck_envelope * 0.13

        kick_phase = time % beat
        kick = tone(72 - 28 * min(kick_phase / 0.12, 1), time) * math.exp(-26 * kick_phase) * 0.19

        half_beat = beat / 2
        shaker_phase = time % half_beat
        shaker = (random.random() * 2 - 1) * math.exp(-48 * shaker_phase) * 0.028

        value = max(-0.85, min(0.85, pad + pluck + kick + shaker))
        frames.append(value)

    with wave.open(str(OUTPUT), "wb") as audio:
        audio.setnchannels(2)
        audio.setsampwidth(2)
        audio.setframerate(SAMPLE_RATE)
        for value in frames:
            left = int(value * 32767)
            right = int(value * 0.94 * 32767)
            audio.writeframesraw(struct.pack("<hh", left, right))

    print(f"Created {OUTPUT}")


if __name__ == "__main__":
    main()
