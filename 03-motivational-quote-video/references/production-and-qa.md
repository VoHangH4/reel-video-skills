# Production and QA

## Build sequence

1. Lock source, translation, and narration.
2. Select 9:16 or 16:9 and set duration from the final voice file.
3. Generate or license the background visual and inspect it.
4. Generate the Vbee voice file and listen to the whole file.
5. Add licensed music and implement voice-first volume automation.
6. Adjust Remotion phases to the actual spoken timing.
7. Run `npm run lint` and render one review MP4.
8. Run the bundled QA script and inspect its contact sheet.
9. Render stills before, during, and after every major layer handoff.

## Commands

```powershell
npm run lint
npm run render:vertical
python scripts\qa_video.py --video output\vertical.mp4 --format 9:16 --expected-duration 20
```

For landscape:

```powershell
npm run render:landscape
python scripts\qa_video.py --video output\landscape.mp4 --format 16:9 --expected-duration 25
```

## Automated checks

- H.264 video and AAC audio.
- 1080 x 1920 for 9:16 or 1920 x 1080 for 16:9.
- 30 fps unless explicitly changed.
- Duration near the requested target.
- Full decode succeeds.
- No long black frames.
- Audio exists and measured peak does not clip.
- JSON manifest and contact sheet are created.

## Required visual and listening checks

- Correct quotation, translation, author, date, and attribution.
- No text overflow, cropped accents, fallback font, or malformed Vietnamese marks.
- No quote mark or next-phase layer visible behind the outgoing hook.
- No generated text, logo, watermark, or distracting image artifact.
- Voice begins promptly, sounds convincing, and stays intelligible.
- Music has motivational energy without masking the voice.
- Ending is intentional, with no unused tail.

Automated checks do not replace watching the finished video from start to finish.
