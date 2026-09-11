import asyncio
from pathlib import Path

import edge_tts


ROOT = Path(__file__).resolve().parents[1]
WORDS = [
    ("resilient", "resilient", "Children are often more resilient than we expect."),
    ("curious", "curious", "She is curious about how the machine works."),
    ("achieve", "achieve", "Small steps can help you achieve a big goal."),
    ("confident", "confident", "He feels confident before the presentation."),
    ("generous", "generous", "It was generous of her to share her lunch."),
    ("focus", "focus", "Please focus on one task at a time."),
    ("grateful", "grateful", "I am grateful for your support."),
    ("improve", "improve", "Practice every day to improve your English."),
    ("opportunity", "opportunity", "This course is a great opportunity to learn."),
    ("sustainable", "sustainable", "We need sustainable solutions for our cities."),
]
VOICES = {
    "us": "en-US-JennyNeural",
    "uk": "en-GB-SoniaNeural",
}


async def save(text: str, voice: str, path: Path, rate: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    await edge_tts.Communicate(text=text, voice=voice, rate=rate).save(str(path))


async def main() -> None:
    for slug, word, example in WORDS:
        for accent, voice in VOICES.items():
            folder = ROOT / "public" / "audio" / slug
            print(f"Generating {slug} {accent}...")
            await save(word, voice, folder / f"{accent}-word.mp3", "-12%")
            await save(example, voice, folder / f"{accent}-example.mp3", "-6%")


if __name__ == "__main__":
    asyncio.run(main())
