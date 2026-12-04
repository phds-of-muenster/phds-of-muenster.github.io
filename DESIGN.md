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

One colour per post from the seven palette colours above. The category colour is only a suggestion: colours rotate for variety, never the same colour as the post before, and layout plus colour never repeats within 9 posts. Set it as "color" in the post data. No gradients, shadows, photos of people, AI images, emoji, running heads or footer notes.

## Text on images

- Short and in English; the event title stays in its original language.
- Language only if the event is in German ("in German").
- Never "link in bio" on single posts (that belongs in the caption).
- Deadline as "Register by 14 Jan"; no deadline known: "Register now".
- No middle dots as separators; use a line break or a comma.
- Less is more: kicker, title, at most one subtitle, date, times, deadline.

## Layouts

Nine single-post layouts in `scripts/render.py` (Paul, 4.12.: clearly different, but recognisably one brand). Sample with the same content: docs/Layout-Varianten.jpg.
- S1 Bogen: headline on top, the arch fills the rest (date inside)
- S2 Großes Datum: huge day number top right, colour band at the bottom
- S3 Farbfeld: colour field on top, arcade row, date below
- S4 Fenster: whole page in the colour, a cream arch window with the pictogram, text centred
- S5 Ticket: an admission ticket with a date stub and perforation
- S6 Kalenderblatt: tear-off calendar sheet with month header and huge day
- S7 Giebel: the Prinzipalmarkt skyline of stepped gables along the bottom, the tallest house carries the date
- S8 Arkaden-Trio: three arches like the Prinzipalmarkt facade, one fact each (date, when, where)
- S9 Kreis: big colour circle cut by the page edge with the date
All take the same fields: kicker, title (S1: head1/head2), sub, day_big, month_big, date_big, time, place, register, picto, cat/color.
Weekly overview: W1 Liste, W2 Wochenleiste (W3 kept, not used). Experimental concepts in concepts.py are named K1, K2 ….
- Variety is the point: no layout that is among the last 5 single posts (by post date), and vary pictogram, size and position. Two posts in a row must never look alike.
- Pick the layout that suits the content: long titles S2, S5, S8; striking single date S6, S9; strong scene S1, S4; many facts S8. Say in the note why.
- Same brand everywhere: cream, ink, exactly one palette colour, LM Roman, the arch motif, the round stamp.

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
