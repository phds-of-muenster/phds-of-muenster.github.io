"""Photo carousel (Paul, 13.12.): a cover in our house style over one photo, then one slide per photo.

    python3 scripts/carousel.py <spec.json> <outdir>

spec: {"cover": {"photo": "<path>", "focus": 0.5, "color": "#AE93A6",
                 "blocks": [compose blocks drawn over the photo, see compose.py]},
       "slides": [{"photo": "<path>", "focus": 0.5}, ...],
       "kicker": "PhD Writing Retreat, Bacharach"}
Writes slide_01.jpg (cover), slide_02.jpg ... at 1080 x 1350 and story.jpg (story version of the cover).
Every photo slide looks the same: the whole photo (never cropped, nobody cut off) fitted into one box on cream,
the kicker above and the handle below. The story is the cover as a card on plain cream (Paul, 13.12.).
"""
import base64, io, json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent))
import render as R
from compose import build
from story import make_story

W, H = 1080, 1350
CREAM, INK = (243, 236, 221), (30, 27, 24)
CAPS = str(R.ROOT / "assets/fonts/lmromancaps10-regular.otf")
COMPOSE = build(vars(R))


def load(path):
    return ImageOps.exif_transpose(Image.open(path)).convert("RGB")


def fill(im, focus=0.5):
    """Crop to 4:5 and scale to 1080 x 1350."""
    w, h = im.size
    if w / h > W / H:  # wider than 4:5: crop the sides
        nw = round(h * W / H); x = round((w - nw) / 2); im = im.crop((x, 0, x + nw, h))
    else:
        nh = round(w * H / W); y = round((h - nh) * focus); im = im.crop((0, y, w, y + nh))
    return im.resize((W, H), Image.LANCZOS)


def spaced(d, cx, y, text, font, fill_):
    widths = [d.textlength(ch, font=font) for ch in text]
    x = cx - (sum(widths) + 5 * (len(text) - 1)) / 2
    for ch, w in zip(text, widths):
        d.text((x, y), ch, font=font, fill=fill_); x += w + 5


BOX_W, BOX_H, TOP = 960, 1010, 170  # every photo slide framed the same way (Paul, 13.12.: all with bars or none)


def slide(path, focus, kicker):
    """Whole photo, never cropped, fitted into the same box on cream; kicker above, handle below."""
    im = load(path)
    sc = min(BOX_W / im.width, BOX_H / im.height)
    pw, ph = round(im.width * sc), round(im.height * sc)
    page = Image.new("RGB", (W, H), CREAM)
    page.paste(im.resize((pw, ph), Image.LANCZOS), ((W - pw) // 2, TOP + (BOX_H - ph) // 2))
    d = ImageDraw.Draw(page)
    spaced(d, W / 2, TOP - 92, kicker, ImageFont.truetype(CAPS, 34), INK)
    spaced(d, W / 2, TOP + BOX_H + 58, "@phds_of_muenster", ImageFont.truetype(CAPS, 30), INK)
    return page


def cover(spec, out):
    from playwright.sync_api import sync_playwright
    c = spec["cover"]
    buf = io.BytesIO(); fill(load(c["photo"]), c.get("focus", 0.5)).save(buf, "JPEG", quality=92)
    bg = base64.b64encode(buf.getvalue()).decode()
    body = COMPOSE({"color": c["color"], "blocks": c["blocks"]})
    body = body.replace('<div class="p">', f'<div class="p"><img src="data:image/jpeg;base64,{bg}" '
                        f'style="position:absolute;left:0;top:0;width:{W}px;height:{H}px">', 1)
    with sync_playwright() as pw:
        b = pw.chromium.launch(args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": W, "height": H})
        pg.set_content(f"<html><head><meta charset='utf-8'><style>{R.CSS}</style></head><body>{body}</body></html>")
        pg.wait_for_timeout(200)
        bad = pg.evaluate(R.FIT_JS) + pg.evaluate(R.GAP_JS)
        png = out / "slide_01.png"
        pg.screenshot(path=str(png), clip={"x": 0, "y": 0, "width": W, "height": H})
        b.close()
    im = Image.open(png).convert("RGB"); png.unlink()
    im.save(out / "slide_01.jpg", quality=93)
    make_story(im, plain=True).save(out / "story.jpg", quality=93)
    return bad


if __name__ == "__main__":
    spec = json.loads(Path(sys.argv[1]).read_text()); out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    bad = cover(spec, out)
    for i, s in enumerate(spec["slides"], start=2):
        slide(s["photo"], s.get("focus", 0.5), spec.get("kicker", "")).save(out / f"slide_{i:02d}.jpg", quality=92)
    print("overflow:", bad or "none")
