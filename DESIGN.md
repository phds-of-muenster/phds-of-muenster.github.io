# Design guide: PhDs of Münster (binding for the design role)

Calm posters in cream and ink, set in Latin Modern, built on the arch of the Prinzipalmarkt arcades.
The templates set direction and grid; within these rules the designer may vary and combine.
Paul approves every post. Changes to this guide only with Paul's approval.

## Tokens

| | Value |
|---|---|
| Background | cream `#F3ECDD` |
| Text | ink `#1E1B18`, secondary `#625B52` |
| Category colours (ink text on all of them) | Wohlbefinden sage `#8CA392`, Workshop dusty blue `#93A3BA`, Networking sand `#E0B66A`, Karriere clay `#D08B71`, Schreiben mauve `#AE93A6`, Social rose `#DDA0A0`, Info stone `#C9BFAE` |
| Type | LM Roman 10 (regular, bold, italic), LM Roman Caps 10 for kickers |
| Sizes (1080 px wide) | headline bold caps 96–132; big date 116–150; meta 32–38 italic; kicker caps 28 |
| Grid | outer margin 80 px, spacing in steps of 8 px |
| Logo | the PhD representatives' round stamp, about 112 px, in a bottom corner; never altered |

One category colour per post. No gradients, shadows, photos of people, AI images, emoji, running heads or footer notes.

## Text on images

- Short and in English; the event title stays in its original language.
- Language only if the event is in German ("in German").
- Never "link in bio" on single posts (that belongs in the caption).
- Deadline as "Register by 14 Jan"; no deadline known: "Register now".
- No middle dots as separators; use a line break or a comma.
- Less is more: kicker, title, at most one subtitle, date, times, deadline.

## Layouts

Presets in `scripts/render.py`: S1 Bogen, S2 Großes Datum, S3 Farbfeld (single posts); W1 Liste, W2 Wochenleiste (weekly overview). W3 is kept but not used.
- The rotation in the sheet is the default. The designer may deviate when content fits another layout better (e.g. a very long title, a striking single date, a strong scene) and says so in the note.
- Never the same layout twice in a row.
- New layouts and variations are built from `scripts/kit.py` in `scripts/concepts.py`. At most one new concept per week, shown as an alternative (`alt_<name>.jpg`) next to the standard draft. Used in posts only after Paul approves it; then it is added here and to the rotation.

## Pictograms (event-specific)

Built per event from `scripts/pictos.py`. A scene tells in one glance what happens at the event and when:
- **Activity first:** what people do there (walking, talking, writing, presenting, travelling) via figures in poses (walk, stand, talk, read, wave) and what they hold (suitcase, book, cup, laptop) or wear (graduation cap).
- **Topic second:** one object for the subject (globe or plane for abroad, briefcase or mortarboard for careers, book and pen for writing, speech bubbles for networking, leaf, heart or sun for well-being, laptop for online, microphone for talks, Münster motifs: arcade, gable, bike).
- **Season third:** a tree in the season of the event date (winter Dec–Feb, spring Mar–May, summer Jun–Aug, autumn Sep–Nov), snowflake, sun or cloud.
- 1 to 4 elements on one ground line. One scene per post. No pictograms on weekly overviews.
- Style: single-weight ink line, round ends, flat accent fills, no faces, no text, no detail. Missing motifs may be drawn as new primitives in `pictos.py` in exactly this style.
- The renderer removes a scene that would touch text and reports it; then use fewer elements or another layout.

Examples: Walk & Talk on going abroad in December = walking figure with suitcase, second walker, winter tree. Networking workshop = three figures talking with speech bubbles. Writing workshop = reading figure, book with pen.

## Quality check before "Zur Freigabe"

1. `render.py` reports `overflow: none` (no text outside the page, no text on text, no scene on text).
2. Look at the rendered JPG yourself: hierarchy clear, nothing cramped, scene readable at phone size.
3. All facts match the event page.
