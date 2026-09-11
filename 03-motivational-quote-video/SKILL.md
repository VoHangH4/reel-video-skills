---
name: motivational-quote-video
description: Research, script, design, narrate with Vbee, animate in Remotion, render, and verify premium cinematic motivational quote videos in Vietnamese or other languages, with selectable 9:16 or 16:9 layouts, expressive text reveals, licensed music ducked below narration, source attribution, and batch production after approval. Use for video truyền động lực, câu nói nổi tiếng của vĩ nhân, quote Shorts/Reels/TikTok, inspirational YouTube videos, or adapting the bundled approved vertical and landscape templates.
---

# Motivational Quote Video

Use Remotion as the deterministic master timeline. Keep quotations, attribution, captions, dates, CTA, and all essential information code-native. Use generated or licensed raster media only as the visual layer.

## Start

1. Inspect and preserve an existing project when one is supplied.
2. Otherwise scaffold the bundled starter:

```powershell
python scripts/scaffold_project.py --target "D:\path\to\motivational-quotes"
cd "D:\path\to\motivational-quotes"
npm install
```

3. Read the references required by the task:
   - Read [references/research-and-rights.md](references/research-and-rights.md) before approving a quotation or media source.
   - Read [references/art-direction-and-typography.md](references/art-direction-and-typography.md) before generating imagery or laying out Vietnamese text.
   - Read [references/audio-vbee.md](references/audio-vbee.md) before synthesizing or mixing audio.
   - Read [references/production-and-qa.md](references/production-and-qa.md) before rendering or declaring completion.
   - Read [references/approved-baselines.md](references/approved-baselines.md) when matching the two approved samples.

## Define the video

Require or reasonably derive:

- Exact quotation and author.
- Source URL, work, speech, date, and language where available.
- Exact quote versus translation or creative paraphrase.
- Format: 9:16 at 1080 x 1920, or 16:9 at 1920 x 1080.
- Target duration, usually 18 to 30 seconds.
- Narration language and voice.
- Intended platform, audience, branding, and CTA.

If orientation is not specified, offer 9:16 for Shorts/Reels/TikTok and 16:9 for YouTube or presentation screens. Do not silently render both unless requested.

## Produce

1. Verify the quote and record it in `research/claim-source-ledger.md`.
2. Write a short narration with hook, exact quote, attribution, and clearly separated interpretation.
3. Generate or license one strong visual concept. Use this base prompt language: `premium cinematic editorial photography, emotionally charged, dramatic directional lighting, refined composition, rich natural texture, sophisticated color grading, no text, no logo, no watermark`.
4. Keep all important text in Remotion. Normalize Vietnamese strings to Unicode NFC.
5. Generate Vbee narration as a separate file. Prefer `HN - Anh Khôi`, story style, when it fits the motivational tone; confirm the current Vbee voice code instead of guessing it.
6. Mix energetic instrumental music below narration with fades and ducking.
7. Animate the hook, quotation, attribution, and conclusion in distinct non-overlapping phases.
8. Render one 9:16 or 16:9 review sample and run QA.

## Locked quality rules

- Start narration near 0.6 seconds unless the creative direction requires a different hook.
- Do not leave an unused tail after the spoken content.
- Use the bundled self-hosted Spectral font for Vietnamese serif display text.
- Never rely on Georgia or an unverified font fallback for Vietnamese diacritics.
- Make quote-layer opacity equal to `quoteIn * quoteOut`; do not let a quote mark exist at frame 0 behind the intro.
- Visually inspect words with stacked Vietnamese diacritics and all phase transitions.
- Keep narration clearly dominant. Target music roughly 10 to 15 dB below voice during speech, then permit a modest lift in non-speech sections.
- Preserve headroom and avoid clipping. A practical final peak target is at or below -1 dBFS.
- Do not use generated imagery containing text, logos, signatures, or watermarks.

## Approval and batching

Create no more than two representative samples before batch production. Wait for approval of voice, music, typography, pacing, imagery, attribution, and format before rendering a full series.

After approval, reuse the same typography, animation grammar, audio profile, and QA thresholds while varying the visual metaphor and color treatment enough to avoid a repetitive feed.

## Completion

Do not claim completion until TypeScript passes, the full MP4 decodes, codecs and dimensions match the selected format, no long black frames appear, contact sheets and transition stills pass visual review, Vietnamese glyphs are intact, voice remains intelligible over music, and the output manifest records sources and licenses.

## Security

Keep Vbee credentials in environment variables only. Never write secrets into source files, prompts, manifests, rendered metadata, or the skill. Do not retry a billable synthesis POST automatically; poll only the request already created.
