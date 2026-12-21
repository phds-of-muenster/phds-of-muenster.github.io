# Design guide: PhDs of Münster (binding for the design role)

Calm posters in cream and ink, set in Latin Modern, built on the arch of the Prinzipalmarkt arcades.
The templates set direction and grid; within these rules the designer may vary and combine.
Paul approves every post. Changes to this guide only with Paul's approval.

## Tokens

| | Value |
|---|---|
| Background | cream `#F3ECDD`; since 20.12. a page may also be ink or the post colour ("bg") |
| Text | ink `#1E1B18`, secondary `#625B52` |
| Category colours (ink text on all of them) | Wohlbefinden sage `#8CA392`, Workshop dusty blue `#93A3BA`, Networking sand `#E0B66A`, Karriere clay `#D08B71`, Schreiben mauve `#AE93A6`, Social rose `#DDA0A0`, Info stone `#C9BFAE` |
| Type | LM Roman 10 (regular, bold, italic), LM Roman Caps 10 for kickers |
| Sizes (1080 px wide) | headline bold caps 96–132 (on a cover at least 60); big date 116–150; meta 32–38; kicker caps 34; nothing below 28 px (render.py flags it) |
| Grid | outer margin 80 px, spacing in steps of 8 px |
| Logo | the PhD representatives' round stamp, about 112 px, in a corner (usually bottom, top-left allowed); never altered; on ink pages its light version ("light": true) |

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
- Brand: cream background (or, sparingly, an ink or colour page, see below), ink text, exactly one palette colour (the category colour is a suggestion; never the same colour as the post before), LM Roman, at least one arch or arcade or gable element, the round stamp exactly once.
- Hierarchy: the title is the most prominent text, then the date; kicker, times, place and registration smaller. Big numbers may bleed over the page edge ("bleed": true).
- Space: text keeps at least 48 px from the page edge and at least 18 px from other text groups; inside a stack use gap 16–32. No text on text, no line, logo or pictogram touching text, no cramped corners, no tiny leftover gaps between shapes (either clearly apart, at least 40 px, or clearly touching).
- Variety: before composing, look at the last 9 posts (drafts/*/render.json and the images). Do not reuse their main shape, its position or the colour of the post before. Two posts in a row must never look alike.
- render.py must report "overflow: none" (it also checks edges, gaps, lines, logo and pictogram). Then run scripts/similarity.py, then look at the image yourself at phone size: calm, balanced, nothing squeezed. If in doubt, simplify.
- Store the composition in the post's render.json (it is the record of the design).
Weekly overview: W1 Liste, W2 Wochenleiste (W3 kept, not used); they may also be composed freely with "C".

## Event carousels and the extended kit (Paul, 20.12.)

Why (research 20.12.): Instagram ranks sends and saves highest; carousels get about nine times more saves
than single images and are shown again to people who scrolled past; "pictures of words" do badly in
higher-education accounts; our own best posts so far were carousels with our own photos. So:

- Every single event post is a carousel of two slides: slide 1 is the cover (the title, shortened to
  at most about 40 characters if needed, and the date, nothing else), slide 2 is the details card. Put both in render.json as "slides": [{"bg": ..., "blocks": [...]},
  {"bg": ..., "blocks": [...]}]; render.py writes <id>_slide1.jpg, <id>_slide2.jpg, <id>.jpg (= cover) and
  the story from the cover. Save them as drafts/<folder>/slide_01.jpg, slide_02.jpg, post.jpg (copy of the
  cover) and story.jpg; post.json gets "type": "carousel". Info posts may use more slides when the content
  needs it; weekly overviews stay single images.
- Details card: the title, then a "facts" block with rows When / Where / Language (only if not obvious) /
  Sign-up / By ("CERes, not us"; our own events: "Us, the PhD reps") and the stamp. No stock lines such as
  "The details", "Save the date", "Details →" or "Swipe". The order of the rows is fixed so people find things at once; everything else varies
  from post to post: page colour (cream, or the post colour), the shape (arch, circle, arcade row, gables),
  its position, one or two columns ("columns": 2), the bar colour.
- Covers are composed freely and must not look like any of the 9 neighbouring posts. New blocks in
  scripts/compose.py: page colour "bg" ("ink" or "accent", at most every third post), role "display" (large
  italic, mixed case), text "outline" (outlined letters) and "rotate" (e.g. -90 for a title along the edge),
  arch "stroke" (outline arch), "badge" (round tilted sticker, e.g. "In German"), "pattern" (tiled small arches,
  rings or dots), "ticket" (admission ticket with stub), "tape" (tilted band; "repeat": false for one centred
  text), "timeline" (sessions of a series), "frame" (frame round the page), "ringtext" (title running round a
  circle), "facts" (details card), "month" (only if its digits stay at least 28 px, i.e. at least 600 px wide).
  Logo "light": true on ink pages. See data/compose_examples.json (x_carousel_*, x_cover_*) and
  docs/Baukasten_v4.jpg.
- Readability: nothing under 28 px; cover headline at least 60 px; one strong eye-catcher per cover.
  The profile grid crops every post to 3:4 (about 34 px off each side), so keep text at least 48 px from
  the edges (as before).
- No hooks made up for the post: no question as a headline (unless the event's own title is a question),
  no catchy line the event does not use itself. See "Made by a person" below.
- Similarity check (required): after rendering, run python3 scripts/similarity.py drafts/<folder>. It compares
  the cover and the details card, colour blind, with the 9 drafts nearest in date and flags the same colour as
  the post before. Only "similar: none" may go to Paul; otherwise compose again.
- Photos: if Paul supplies photos of venues or of our own events (people only with consent), a photo may
  be the cover with a brand element over it (see scripts/carousel.py). No stock or AI images.

## Made by a person, not by a machine (Paul, 20.12.)

Paul found the library post "too AI": a question as the headline ("Is the library open?") and an
explanatory legend ("Lights on: at least one is open"). Posts must read and look as if a careful person
made them. Avoid these tells:

Text (captions and words on images):
- a question as the opening line or headline; rhetorical openers ("Ready to …?", "Ever wondered …?",
  "Here's what …", "Whether you're …", "Bereit für …?", "Egal ob …")
- "not just X, but Y", "it's not X, it's Y", "nicht nur … sondern", "mehr als nur"
- lists of three again and again ("clear, calm and focused"); neat summary closers ("Kurz gesagt", "Fazit")
- hype words: unlock, elevate, dive into, journey, seamless, empower, level up, game changer, delve,
  tapestry, embark; entdecke, tauche ein, spannende Einblicke, wertvolle Tipps, nicht verpassen,
  maßgeschneidert, ganzheitlich, Mehrwert
- em dashes (—), several exclamation marks, emojis
- stock micro-copy that sits on every post: "Save the date", "Save for later", "Details →", "Swipe",
  "Stay tuned", "The details"
Design:
- a clever concept that needs a legend to be understood (lit windows = open); show the information
  directly instead (a timetable, a date, a place)
- the same tidy template every time; decoration that carries no information; perfect symmetry for its own sake
- invented taglines under the title ("When you can still get in")
Write like the PhD reps talk: plain, specific, a little dry; the facts first. Run
`python3 scripts/tells.py drafts/<folder> [--title "<official title>"]` (reels: `--render data/reels/<file>.json`);
it must print "tells: none". The "Wusstest du? / Did you know?" label of offer reels stays allowed.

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
2. `scripts/similarity.py drafts/<folder>` reports `similar: none` and `scripts/tells.py drafts/<folder>` reports `tells: none`.
3. Look at the rendered JPGs yourself (cover and details card): hierarchy clear, nothing cramped, readable at phone size.
4. All facts match the event page.
