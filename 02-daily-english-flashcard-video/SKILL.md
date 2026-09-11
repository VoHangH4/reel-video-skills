---
name: daily-english-flashcard-video
description: Create, customize, render, and verify premium vertical English vocabulary flashcard videos with Remotion, US or UK pronunciation, Vietnamese meaning, example narration, cinematic editorial imagery, background music ducking, batch rendering, and per-video QA manifests. Use for "mỗi ngày một từ", daily English word videos, vocabulary Shorts/Reels/TikTok, language-center branded flashcards, or extending an existing daily-word-flashcards project.
---

# Daily English Flashcard Video

Produce consistent 20-second vocabulary videos with Remotion as the deterministic master timeline. Keep the word, IPA, meaning, example, translation, brand, and CTA code-native. Use generated or licensed raster imagery only for the visual layer.

## Start

1. If the user provides an existing project, inspect and extend it without overwriting unrelated work.
2. Otherwise scaffold the bundled starter:

```powershell
python scripts/scaffold_project.py --target "D:\path\to\daily-word-flashcards"
```

3. Install dependencies in the new project:

```powershell
npm install
python -m pip install edge-tts
```

4. Read [references/art-direction.md](references/art-direction.md) before creating any word image.
5. Read [references/production-and-qa.md](references/production-and-qa.md) before rendering or declaring completion.

## Content contract

Require or derive these fields for each word:

```ts
{
  word, slug, partOfSpeech,
  ipa: {US, UK},
  meaning, example, translation,
  visualLabel, image, imageFocus,
  colors: [primary, secondary]
}
```

Verify spelling, part of speech, IPA, meaning, example grammar, and translation before production. Do not invent uncertain IPA. Distinguish US and UK pronunciation when they differ.

## Locked timeline

- Canvas: 1080 x 1920, 9:16, 30 fps.
- Duration: 600 frames, 20 seconds.
- Word voice begins at frame 36, second 1.2.
- Meaning appears shortly after the word voice.
- Example voice begins at frame 285, second 9.5.
- CTA finishes by frame 599. Do not leave an unused tail.
- Music starts immediately, fades in and out, and ducks under both voice sections.

Change these defaults only when the user explicitly requests a different format.

## Visual workflow

For every produced word:

1. Create one distinct visual metaphor, not a literal classroom icon.
2. Use the `imagegen` skill or a properly licensed stock source.
3. Apply the mandatory prompt system in [references/art-direction.md](references/art-direction.md).
4. Save final images inside `public/images/words/`, never in a temporary or Codex-generated folder.
5. Put the image behind a dark readability overlay and inside the visual-memory card.
6. Preserve all important text as Remotion layers. Never ask an image model to render the vocabulary content.

Do not use emoji, clipart, childish illustration, visible AI text, logos, or watermarks in production visuals.

## Audio workflow

1. Generate separate word and example audio for each accent.
2. Default voices in the starter are `en-US-JennyNeural` and `en-GB-SoniaNeural` through `edge-tts`.
3. Treat `edge-tts` as an MVP dependency. Check provider terms or replace it with an approved commercial TTS provider for client work.
4. Keep narration at unity unless measured clipping requires adjustment.
5. Keep music clearly below voice. Duck music during speech and retain a safe peak below -1 dBFS.
6. Listen to representative word and example files. A successful command is not proof of correct pronunciation.

## Approval gate

Render one to three samples before a batch. Do not render the full list until the user approves design, pacing, pronunciation, imagery, and music balance.

Use:

```powershell
npm run render:review
```

Edit `scripts/render-review.mjs` to select the review words.

## Batch production

After approval:

1. Add the approved words to `src/data/words.ts`.
2. Generate all required audio and images.
3. Ensure every composition resolves its assets.
4. Run `npm run render:all`.
5. Run QA for every final MP4 and retain its manifest.

## Completion gate

Do not claim completion unless all required videos pass:

- TypeScript compilation.
- H.264 video and AAC audio.
- 1080 x 1920 at 30 fps.
- Approximately 20.01 seconds after AAC muxing.
- Voice detected near second 1.2.
- Word and example voice at least 10 dB above the music-only reference segment.
- Audio peak at or below -1 dBFS.
- No long black frames.
- Visual inspection through contact sheets.
- No text overflow, fake image text, logo, or watermark.

Use `python scripts/qa_video.py --video <file> --word <slug> --accent US` for a single video. Keep JSON manifests in `output/manifests/` and contact sheets in `output/qa/`.

## Licensing and security

- Check the current Remotion license for the user or organization before commercial use.
- Confirm stock, generated image, music, and TTS usage rights.
- Do not store API keys in the project, skill, manifest, or rendered metadata.
- Do not copy OpenMontage code. Reuse only general QA concepts implemented independently in this starter.
