# Art direction and typography

## Image prompt contract

Build prompts around the quotation's emotional metaphor, setting, time of day, subject placement, camera language, light, palette, and negative space for code-native type.

Always include this quality clause:

`premium cinematic editorial photography, emotionally charged, dramatic directional lighting, refined composition, rich natural texture, sophisticated color grading, no text, no logo, no watermark`

Also require:

- No captions, letters, numbers, signatures, interface elements, or fake typography.
- No centered stock-photo pose unless the concept calls for it.
- Clear negative space where the selected layout needs text.
- A realistic editorial mood, not clipart, a generic classroom poster, or a glossy motivational cliché.

Use portrait framing for 9:16 and wide environmental framing for 16:9. Inspect the generated image before using it.

## Vietnamese typography

- Use the bundled Spectral font for serif display text and a Vietnamese-safe sans-serif for supporting copy.
- Load local fonts before rendering. Do not depend on fonts installed on the render machine.
- Store all source as UTF-8 and normalize displayed strings to Unicode NFC.
- Avoid aggressive negative letter spacing on small Vietnamese text.
- Test line breaks at final resolution, especially around combined diacritics.
- Keep quotation marks as their own timed layer or inside a quote wrapper, never as part of the outgoing hook.
- Review text at 100 percent scale, not only in a reduced contact sheet.

## Motion grammar

Use four phases: hook, quote reveal, attribution, interpretation or CTA. Let each phase finish before the next visually dominant layer begins. Prefer opacity, short vertical movement, masks, line draws, and controlled camera drift. Avoid excessive bounce, random zooms, and simultaneous competing animations.
