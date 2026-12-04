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

Presets in `scripts/render.py`, single posts (Paul, 4.12.: same building blocks, always a slightly different arrangement):
- S1 Bogen (arch at the bottom, headline on top), S1b Bogen seitlich (tall arch hanging from the top right with the date, headline left)
- S2 Großes Datum (huge day number top right, band at the bottom), S2b Datum unten (band on top, huge day number rising from the bottom left)
- S3 Farbfeld (colour field on top, arcade row below), S3b Farbfeld unten (title on cream, colour field rising from the bottom behind the arcade row)
Weekly overview: W1 Liste, W2 Wochenleiste. W3 is kept but not used. A sample of all six single-post layouts with the same content: docs/Layout-Varianten.jpg.
- Variety is the point: never one of the same six layouts within the last 4 single posts (check the Layout column), and vary the pictogram, its size and position too. Two posts in a row must never look alike.
- The rotation in the sheet is a suggestion. The designer picks the layout that fits the content best within the rule above and says why in the note.
- New layouts and variations are built from `scripts/kit.py` in `scripts/concepts.py`. At most one new concept per week, shown as an alternative (`alt_<name>.jpg`) next to the standard draft. Used in posts only after Paul approves it; then it is added here and to the rotation.

## Pictograms (event-specific, sparing)

Built per event from `scripts/pictos.py`. Default: **one single pictogram** per post, the one that says most about this event (e.g. book and pen for a writing workshop, speech bubbles for networking, leaf for well-being, mortarboard for careers, laptop for an online format).
- **Several elements only when the scene itself tells the event**, e.g. a Walk & Talk: walking figures plus a tree in the season of the event date (winter Dec–Feb, spring Mar–May, summer Jun–Aug, autumn Sep–Nov). Then at most 3 elements on one ground line. Say in the note why the post has a scene.
- No pictograms on weekly overviews.
- Style: single-weight ink line, round ends, flat accent fills, no faces, no text, no detail. Missing motifs may be drawn as new primitives in `pictos.py` in exactly this style.
- The renderer removes a pictogram that would touch text and reports it; then choose a smaller one or another layout.

Examples: Advanced academic writing = book with pen. Mental health = leaf. Walk & Talk on going abroad in December = walking figure with suitcase, second walker, winter tree.

## Quality check before "Zur Freigabe"

1. `render.py` reports `overflow: none` (no text outside the page, no text on text, no scene on text).
2. Look at the rendered JPG yourself: hierarchy clear, nothing cramped, scene readable at phone size.
3. All facts match the event page.
