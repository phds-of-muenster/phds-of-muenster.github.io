# PhDs of Münster: Instagram pipeline

Event communication for doctoral researchers in Münster (@phds_of_muenster), run by the PhD representatives in the AStA.
A small, human-in-the-loop pipeline: Claude prepares, Paul approves, GitHub publishes.

## How it works

| Role | Runs | Does | Writes |
|---|---|---|---|
| 1. Tabellen-Manager (Claude) | daily 07:37 | checks sources, keeps the event table current, plans post dates | event table (Claude Sheet) |
| 2. Design & Text (Claude) | Mon–Fri 08:20 | writes caption and alt text, renders post and story with `scripts/render.py`, sets "Zur Freigabe", updates the link page, notifies Paul | `site/`, preview, table |
| 3. Instagram-Manager (Claude) | daily 11:40 | moves posts Paul set to "Freigegeben" into `queue/`, reads `published/`, sets "Veröffentlicht" | `queue/`, table |
| Publisher (GitHub Actions) | every 30 min | publishes due items in `queue/` to Instagram, writes `published/` | `published/` |

The event table (Claude Sheet "PhD Münster – Event-Pipeline") is the single source of truth. Nothing is published without Paul's approval.

## Folders

- `DESIGN.md`: binding design guide (tokens, text rules, layouts, event-specific pictograms, quality check).
- `scripts/pictos.py`: pictogram kit (figures, objects, seasons, Münster motifs) for event-specific scenes.
- `scripts/kit.py` and `scripts/concepts.py`: layout building blocks and new layout concepts.

- `scripts/render.py`: post templates S1 Bogen, S2 Großes Datum, S3 Farbfeld; overviews W1 Liste, W2 Wochenleiste (W3 kept, not in rotation). Fits headlines to their box. Also writes a 1080x1920 story.
- `scripts/schedule.py`: posting-date rules v3.
- `scripts/build_linkpage.py`: builds the link-in-bio page into `site/` from `data/linkpage_events.json` and `data/bio_links.json`.
- `scripts/publish_instagram.py`: Instagram API with Instagram Login (container, wait, publish; story optional).
- `templates/`: the editable design canvas sources (Claude Design canvas).
- `assets/`: Latin Modern fonts (GUST Font License), logo, profile picture.

## Setup (once)

1. Settings > Pages: Source "GitHub Actions". The link page then lives at `https://<account>.github.io`.
2. Instagram: switch @phds_of_muenster to a professional **Business** account (stories via API need Business).
3. Meta for Developers: create an app with the use case "Manage messaging and content on Instagram" (Instagram API with Instagram Login), add the Instagram account as tester, generate a long-lived token with `instagram_business_basic` and `instagram_business_content_publish`.
4. Settings > Secrets and variables > Actions: secret `IG_TOKEN` = that token (entered by a person, never by Claude). Optional variable `IG_USER_ID`.
5. Optional, for automatic token refresh: secret `GH_ADMIN_TOKEN`, a fine-grained token with "Secrets: read and write" on this repository.
6. Test: Actions > "Publish to Instagram" > Run workflow (with an empty queue it only checks the token).

## House rules

No middle dots as separators. No "link in bio" on post images, only in captions. Only facts from the organisers' pages. Paul approves every public post.
