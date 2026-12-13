"""Story version of a feed post (1080 x 1920), Paul 5.12.: the post as a framed card, not just pasted on cream.

    python3 scripts/story.py <post.jpg> <story.jpg> [<colour hex>]

Cream page, a large arch in the post colour rising behind the card, the post scaled to 880 px wide with
rounded corners and a soft shadow, a small caps line above ("Neuer Post / New post") and the handle below.
Everything sits clear of Instagram's story controls (top ~250 px, bottom ~220 px).
The Instagram API cannot share a feed post into the story, so this image is posted as the story instead.
If no colour is given, it is taken from the post itself (the most common non-cream, non-ink colour).
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
CREAM, INK = (243, 236, 221), (30, 27, 24)
FONT = Path(__file__).resolve().parent.parent / "assets/fonts/lmromancaps10-regular.otf"
CARD_W, TOP = 880, 330


def hex2rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def accent_of(img):
    """Most common colour of the post that is neither cream nor ink (quantised)."""
    small = img.convert("RGB").resize((108, 135)).quantize(8).convert("RGB")
    best = None
    for n, c in sorted(small.getcolors(64), reverse=True):
        if sum(abs(a - b) for a, b in zip(c, CREAM)) > 40 and sum(c) > 200:
            best = c; break
    return best or (201, 191, 174)


def spaced(draw, xy, text, font, fill, spacing=6, anchor_center=True):
    widths = [draw.textlength(ch, font=font) for ch in text]
    total = sum(widths) + spacing * (len(text) - 1)
    x, y = xy
    if anchor_center: x -= total / 2
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=font, fill=fill); x += w + spacing


def make_story(post, colour=None, plain=False):
    post = post.convert("RGB")
    acc = hex2rgb(colour) if colour else accent_of(post)
    page = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(page)
    # arch in the post colour behind the lower part of the card, running off the bottom edge
    aw, ax, ay = 940, (W - 940) // 2, 760
    if not plain:  # plain = one colour only (cream), no arch
        d.rounded_rectangle([ax, ay, ax + aw, H + aw], radius=aw // 2, fill=acc)
    # card with shadow and rounded corners
    ch = round(CARD_W * post.height / post.width)
    card = post.resize((CARD_W, ch), Image.LANCZOS)
    cx = (W - CARD_W) // 2
    mask = Image.new("L", (CARD_W, ch), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, CARD_W - 1, ch - 1], radius=26, fill=255)
    shadow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(shadow).rounded_rectangle([cx + 6, TOP + 22, cx + CARD_W + 6, TOP + ch + 22], radius=26, fill=90)
    shadow = shadow.filter(ImageFilter.GaussianBlur(26))
    page = Image.composite(Image.new("RGB", (W, H), INK), page, shadow)
    page.paste(card, (cx, TOP), mask)
    d = ImageDraw.Draw(page)
    f = ImageFont.truetype(str(FONT), 40)
    spaced(d, (W / 2, TOP - 78), "Neuer Post / New post", f, INK)
    # handle below the card, on the arch
    on_dark = (not plain) and sum(acc) / 3 < 110
    spaced(d, (W / 2, TOP + ch + 52), "@phds_of_muenster", ImageFont.truetype(str(FONT), 38), CREAM if on_dark else INK)
    return page


if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]
    make_story(Image.open(src), sys.argv[3] if len(sys.argv) > 3 else None).save(out, quality=93)
    print(out)
