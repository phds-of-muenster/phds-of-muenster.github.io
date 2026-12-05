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

One colour per post from the seven palette colours above. The category colour is only a suggestion; never the same colour as the post before. Set it as "color" in the post data. No gradients, shadows, photos of people, AI images, emoji, running heads or footer notes.

## Text on images

- Short and in English; the event title stays in its original language.
- Language only if the event is in German ("in German").
- Never "link in bio" on single posts (that belongs in the caption).
- Deadline as "Register by 14 Jan"; no deadline known: "Register now".
- No middle dots as separators; use a line break or a comma.
- Less is more: kicker, title, at most one subtitle, date, times, deadline.

## Layouts: free composition (Paul, 4.12.)

No fixed templates. Every single post and info post is composed individually from the building blocks in
`scripts/compose.py` (layout "C"): colour field, arch (up or down), circle, arcade row, Münster gables, rule,
perforation, calendar sheet, text (kicker, head, sub, meta, date, big number), text stack, pictogram, logo.
The result must be recognisably the brand and fit the content, and no post may look like an earlier one.
Examples: data/compose_examples.json and docs/Freie-Komposition_Beispiele.jpg. The nine presets S1–S9
(docs/Layout-Varianten.jpg) are only inspiration, never a template to copy.

Rules for every composition
- Brand: cream background, ink text, exactly one palette colour (the category colour is a suggestion; never the same colour as the post before), LM Roman, at least one arch or arcade or gable element, the round stamp exactly once.
- Hierarchy: the title is the most prominent text, then the date; kicker, times, place and registration smaller. Big numbers may bleed over the page edge ("bleed": true).
- Space: text keeps at least 48 px from the page edge and at least 18 px from other text groups; inside a stack use gap 16–32. No text on text, no line, logo or pictogram touching text, no cramped corners, no tiny leftover gaps between shapes (either clearly apart, at least 40 px, or clearly touching).
- Variety: before composing, look at the last 9 posts (drafts/*/render.json and the images). Do not reuse their main shape, its position or the colour of the post before. Two posts in a row must never look alike.
- render.py must report "overflow: none" (it also checks edges, gaps, lines, logo and pictogram). Then look at the image yourself at phone size: calm, balanced, nothing squeezed. If in doubt, simplify.
- Store the composition in the post's render.json (it is the record of the design).
Weekly overview: W1 Liste, W2 Wochenleiste (W3 kept, not used); they may also be composed freely with "C".

## Stories (Paul, 5.12.)
The story of a feed post is not the post pasted on cream: scripts/story.py frames it as a card (880 px wide,
rounded corners, soft shadow) on cream, with an arch in the post colour rising behind it, "Neuer Post / New post"
above and the handle below, all clear of Instagram's story controls. render.py writes it automatically as
story.jpg. (The Instagram API cannot share a feed post into the story, so this image is posted instead.)
Reels go to the story as the reel video itself.

## Reels: formats and free composition (Paul, 5.12.)

Reels are composed freely from the same building blocks as posts (scripts/reel.py, scenes whose blocks carry "b",
on the 1080 x 1920 page). No reel looks exactly like an earlier one, but every reel is clearly the brand:
cream and ink, one palette colour, LM Roman, arch/arcade/gable elements, the progress bars at the top, the round
stamp exactly once (last scene). Example: data/reels/2026-12-21_genai-lab.json.

Formats (pick the one that fits the content; "Wusstest du?" is not the default)
- Wusstest du? / Did you know?: only for ongoing offers and contact points that are not a single dated event
  (counselling, advice services, funding contacts). Hook "Wusstest du?" plus the surprising fact.
- Event: a single event or a series with many details (e.g. GenAI Lab). Hook = the event name and what you get,
  then who it is for, dates, place and language, and a call to action (Register now / Einfach vorbeikommen). No "Did you know?".
- Rückblick: our own photos or clips from an event (only with consent of everyone shown).
- Überblick: a short list topic (e.g. where to go with which question), 3 to 5 points, one per beat.

Rules for every reel
- 10 to 18 s, 3 to 6 scenes; each scene readable in its time (at least about 2.5 s; things appear early, nothing in the last 0.6 s).
- Bilingual: the main language large, the translation smaller and italic below (German first unless the event is in English).
- The first frame is the cover: hook visible from frame 0 ("at": -1) and inside the middle 4:5 area (y 285 to 1635).
- Safe area for text: x 60 to 1000 (930 below y 1100), y 210 to 1520; text at least 34 px (body 44 px or more). Shapes may run to the edges.
- Vary from scene to scene (colour field vs. cream, arch, circle, gables, calendar, big number) and use different entrances
  ("anim": rise, fade, left, right, grow, wipe, wipe-up, wipe-down, wipe-left). Look at the last 4 reels and do not repeat
  their main shapes, cover composition or colour.
- reel.py must print "problems: none" (checks safe area, gaps, sizes, lines, logo, pictograms, timing). Then look at
  stills (--still) of every scene and at a contact sheet of the finished video yourself.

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
