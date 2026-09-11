# Audio and Vbee

## Voice selection

Use Vbee HN - Anh Khôi, story style, as the approved default for a warm, determined motivational read. Start near speed 0.95 for 9:16 and 0.97 for 16:9, then judge the actual delivery. Change the voice when the quote needs a different age, gender, regional identity, or emotional register.

Do not hard-code a guessed voice code. Confirm the current code in the Vbee account or API and pass it through `VBEE_VOICE_CODE`.

```powershell
$env:VBEE_APP_ID='...'
$env:VBEE_ACCESS_TOKEN='...'
$env:VBEE_VOICE_CODE='confirmed-current-code'
$env:VBEE_SPEED='0.95'
node scripts/vbee-tts.mjs script\vertical.txt public\audio\vertical-voice.mp3
```

Keep credentials outside the repository. The bundled script submits one synthesis request and polls that request. If submission fails, investigate before manually retrying because synthesis may be billable.

## Music

The approved creative direction is an energetic cinematic instrumental similar to `Driving Ambition`. If using that exact track, obtain it from the authorized source and record the license and source URL. Do not redistribute a stock-music file merely because it can be downloaded without payment.

Choose music with forward momentum, percussion, rising harmony, and enough midrange space for narration. Avoid muddy pads, weak low-energy beds, or sharp lead instruments competing with speech.

## Mix

- Keep voice at unity unless clipping or processing requires adjustment.
- Fade music in immediately but keep it subordinate once narration begins.
- Target music about 10 to 15 dB below voice during speech.
- Lift music modestly during pauses and the final card.
- Fade music with the actual ending. Do not leave a silent or empty tail.
- Check the mix on headphones and a phone speaker.
- Keep final peaks at or below -1 dBFS when practical.
