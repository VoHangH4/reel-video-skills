# Art direction and mandatory image prompt

Read this file before generating or sourcing visuals for any word.

## Locked visual system

Use a premium cinematic editorial photography style suitable for a modern language-learning campaign. Build one visual metaphor for the word, with realistic materials, restrained color, cinematic light, and enough negative space for Remotion typography.

Every final image must satisfy all of these rules:

- Portrait 9:16 composition.
- Premium cinematic editorial photography.
- Contemporary, intelligent, refined, and suitable for adults.
- Strong visual metaphor linked to the word.
- Clear subject in the lower or middle third.
- Calm negative space in the upper portion for code-native text.
- No text, letters, numbers, typography, captions, or readable writing.
- No logo, brand mark, signature, or watermark.
- No emoji, clipart, cartoon, childish illustration, or classroom-poster aesthetic.
- No split screen, frame, collage, or decorative UI.
- No cheesy motivational-poster treatment.
- No excessive lens flare or oversaturated neon.

## Copy-ready prompt template

Replace the bracketed fields and keep every constraint:

```text
Use case: ads-marketing
Asset type: vertical background image for a premium English vocabulary short video
Primary request: Create a sophisticated visual metaphor for the English word "[WORD]".
Scene/backdrop: [A CONCRETE SCENE THAT EMBODIES THE WORD].
Subject: [ONE CLEAR PRIMARY SUBJECT OR VISUAL RELATIONSHIP].
Style/medium: premium cinematic editorial photography, contemporary education campaign, realistic, tasteful, understated, not a stock-photo cliché.
Composition/framing: portrait 9:16, subject in the lower or middle third, generous calm negative space in the upper half and around the subject for code-rendered typography, strong depth.
Lighting/mood: [CINEMATIC LIGHTING AND EMOTIONAL TONE MATCHING THE WORD].
Color palette: [RESTRAINED PALETTE ALIGNED WITH THE VIDEO THEME].
Materials/textures: realistic tactile surfaces, subtle detail, natural depth of field.
Constraints: no text, no letters, no numbers, no typography, no logo, no brand mark, no signature, no watermark, no frame, no split screen, no collage.
Avoid: childish illustration, cartoon, clipart, emoji, classroom poster, cheesy motivational poster, generic corporate stock photo, oversaturated neon, excessive lens flare, malformed objects.
```

## Example prompts

### Resilient

```text
Create a sophisticated visual metaphor for "resilient": a vivid green plant pushing upward through a narrow crack in dark wet concrete after rain, distant city softly blurred. Premium cinematic editorial photography, portrait 9:16, plant in the lower middle third, generous negative space above, early-morning light after a storm, deep charcoal and muted violet-blue shadows with a natural green accent. No text, letters, numbers, logo, watermark, frame, split screen, cartoon, clipart, emoji, or motivational-poster styling.
```

### Curious

```text
Create a sophisticated visual metaphor for "curious": a modern magnifying lens revealing the intricate mechanics of a precision watch on a dark design desk, details crisp through the lens and surroundings softly out of focus. Premium cinematic editorial photography, portrait 9:16, main discovery in the lower middle third, generous negative space above, deep teal and graphite with cool cyan and small brass accents. No readable writing, text, letters, numbers, logo, watermark, people, cartoon, clipart, or detective cliché.
```

### Achieve

```text
Create a sophisticated visual metaphor for "achieve": a lone abstract human silhouette on the final steps of a monumental architectural staircase reaching a bright high platform above mist. Premium cinematic editorial photography with restrained architectural surrealism, portrait 9:16, stairs rising from the lower third, small silhouette near the destination, negative space in the upper left, calm warm sunrise light, burnt amber and charcoal. No text, letters, logo, watermark, trophy, collage, exaggerated victory pose, cartoon, clipart, or cheesy success-poster styling.
```

## Validation

Inspect every generated image before use. Reject it when it contains fake text, watermark-like marks, broken anatomy or geometry, weak relation to the word, poor 9:16 framing, or insufficient text-safe space. Save the approved project-bound image under `public/images/words/<slug>-vN.png`.
