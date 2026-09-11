# Approved baselines

Use these as style and QA references, not as a requirement to reuse the same people, quotation, imagery, or colors.

## Vertical baseline

- Composition: `Quote-HCM-Vertical`
- Format: 1080 x 1920, 30 fps, 600 frames, about 20 seconds
- Approved voice: Vbee HN - Anh Khôi, story, speed 0.95
- Approved music direction: `Driving Ambition`, with license verification and voice-first ducking
- Narration begins at frame 18, about 0.6 seconds
- Hook exits before the opening quote mark appears
- Final approved project output: `quote-hcm-vertical-v4-layer-fixed.mp4`

## Landscape baseline

- Composition: `Quote-SteveJobs-Landscape`
- Format: 1920 x 1080, 30 fps, 750 frames, about 25 seconds
- Approved voice: Vbee HN - Anh Khôi, story, speed 0.97
- Approved music direction: `Driving Ambition`, mixed more quietly than the rejected V2 music bed
- Narration begins at frame 18, about 0.6 seconds
- Final approved project output: `quote-steve-jobs-landscape-v5-font-fixed.mp4`

## Fixes that must persist

- Self-host Spectral Regular and Bold with `FontFace`, `delayRender`, and `continueRender`.
- Normalize Vietnamese source strings to Unicode NFC.
- Inspect stacked diacritics in words such as `nối`, `về`, `quyết`, `khó`, `giới`, `thể`, and `rõ`.
- Gate the quote wrapper with both entrance and exit opacity. The quote mark must not overlap the hook.
- Inspect at least one still before the transition, one during it, and one after it.
