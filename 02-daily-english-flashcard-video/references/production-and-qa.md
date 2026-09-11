# Production and QA reference

## Build order

1. Validate vocabulary content.
2. Create or license the editorial image.
3. Generate US or UK word and example audio.
4. Add the word entry and image path.
5. Preview in Remotion Studio.
6. Render review samples.
7. Run automated QA.
8. Inspect contact sheets and listen to final audio.
9. Obtain approval before batch rendering.

## Commands

```powershell
npm install
npm run audio
npm run music
npm run lint
npm run studio
npm run render:review
npm run render:all
```

## Audio targets

- Voice start: about 1.2 seconds.
- Example voice start: about 9.5 seconds.
- Voice margin over music-only reference: at least 10 dB.
- Final peak: no higher than -1 dBFS.
- Music must remain audible between voice sections and duck during speech.

## Visual review

Check frames near 0, 5, 10, and 15 seconds. Confirm word size, IPA clarity, meaning-card fit, image crop, example wrapping, translation readability, CTA visibility, and safe margins for Shorts, Reels, and TikTok interfaces.

## Manifest fields

Keep composition, word, accent, output path, contact sheet, duration, dimensions, fps, codecs, audio levels, voice margins, black-frame events, individual checks, and final pass or fail status.
