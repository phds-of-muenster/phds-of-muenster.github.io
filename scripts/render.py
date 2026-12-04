"""Templates v5: v4 poster style, finetuned (Nov 30). Own logo (round stamp). No 'link in bio' on single posts.

Changes vs v4: about 15 % less text, softer cream-leaning palette with ink text
everywhere, 80 px margins, no outlined pill, smaller headline caps.
Every headline is fitted to its box: it shrinks until the longest word fits,
so nothing runs off the post.
Layouts mirror the editable canvas "PhD Reps Münster – Instagram-Vorlagen".
Usage: python3 render_v5.py <posts.json> <outdir>
"""
import json, sys, html, re, base64, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pictos import scene
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image

CREAM, INK, SOFT, MUTE = "#F3ECDD", "#1E1B18", "#625B52", "#857B6E"
CAT = {  # cream-leaning tints, always ink text on them
    "Wohlbefinden": "#8CA392",  # sage
    "Workshop": "#93A3BA",      # dusty blue
    "Networking": "#E0B66A",    # sand
    "Karriere": "#D08B71",      # clay
    "Schreiben": "#AE93A6",     # mauve
    "Social": "#DDA0A0",        # rose
    "Info": "#C9BFAE",          # stone
}
def col(p):
    """Post colour: the category colour, or an explicit "color" (hex) when Paul asks for a specific scheme."""
    return p.get("color") or CAT[p["cat"]]

e = lambda s: html.escape(re.sub(r"\s*·\s*", ", ", s or ""))  # house rule: no middle dots

def _font(name):
    return base64.b64encode((Path(__file__).resolve().parent.parent / "assets/fonts" / name).read_bytes()).decode()
FONTS = "".join(
    f"@font-face{{font-family:'{fam}';src:url(data:font/otf;base64,{_font(f)});font-weight:{w};font-style:{st}}}"
    for fam, f, w, st in [("LM Roman 10", "lmroman10-regular.otf", 400, "normal"), ("LM Roman 10", "lmroman10-bold.otf", 700, "normal"),
                          ("LM Roman 10", "lmroman10-italic.otf", 400, "italic"), ("LM Roman Caps 10", "lmromancaps10-regular.otf", 400, "normal")])

CSS = FONTS + f"""
*{{box-sizing:border-box;margin:0;padding:0}}
body{{background:{CREAM};color:{INK};font-family:'LM Roman 10',serif;-webkit-font-smoothing:antialiased}}
.p{{width:1080px;height:1350px;position:relative;overflow:hidden;background:{CREAM}}}
.b{{font-weight:700}} .i{{font-style:italic}}
.caps{{font-family:'LM Roman Caps 10';letter-spacing:3px;font-size:28px}}
.head{{font-weight:700;text-transform:uppercase;line-height:.9;letter-spacing:-2px}}
.fit{{overflow:hidden}}
.mark{{position:absolute;display:flex;align-items:center;gap:14px;font-family:'LM Roman Caps 10';font-size:22px;letter-spacing:2px;line-height:1.1}}
"""

ROOT = Path(__file__).resolve().parent.parent
_LOGO = base64.b64encode((ROOT / "assets/logo.png").read_bytes()).decode()

def mark(pos, w=112):  # the PhD representatives' own logo (round stamp)
    return f'<img class="mark" alt="" src="data:image/png;base64,{_LOGO}" style="{pos};width:{w}px;height:auto">'

def _lum(hexc):
    r, g, b = (int(hexc[i:i+2], 16) / 255 for i in (1, 3, 5))
    f = lambda v: v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)

def on(c):
    """Text colour on a colour field: ink on light colours, cream on dark ones (e.g. forest green)."""
    return CREAM if _lum(c) < 0.18 else INK

def picto(p, pos, w, h, on_color=False):
    """Optional thematic scene, e.g. "picto": ["walkers", "tree_winter"] (see pictos.py).
    On a colour field the accent fills turn cream; on cream they take the category colour.
    The renderer removes it automatically if it would touch any text."""
    if not p.get("picto"): return ""
    c = col(p)
    acc = (CREAM if on(c) == INK else "#8CA392") if on_color else c
    ink = on(c) if on_color else INK
    return f'<div class="picto" style="position:absolute;{pos};width:{w}px;height:{h}px">{scene(p["picto"], acc, w, h, ink=ink)}</div>'

def arcade(color, y0, n=9, w=1080, h=118):
    aw = w / n
    d = " ".join(f"M{i*aw+10:.0f} {h} V56 A50 50 0 0 1 {(i+1)*aw-10:.0f} 56 V{h}" for i in range(n))
    return f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" style="position:absolute;left:0;top:{y0}px"><path d="{d}" fill="none" stroke="{color}" stroke-width="4"/></svg>'

# ---------- Single event post --------------------------------------------------
def s1_bogen(p):
    c = col(p)
    return f"""<div class="p">
      <div class="head fit" style="position:absolute;left:80px;right:80px;top:80px;font-size:128px;padding-bottom:20px">{e(p['head1'])}<br>{e(p['head2'])}</div>
      <div style="position:absolute;left:150px;right:150px;top:450px;bottom:0;background:{c};color:{on(c)};border-radius:390px 390px 0 0;
                  display:flex;flex-direction:column;align-items:center;text-align:center;padding-top:{290 if p.get('picto') else 210}px">
        <div class="caps">{e(p['kicker'])}</div>
        <div class="b fit" style="font-size:128px;line-height:1;margin-top:24px;letter-spacing:-3px;white-space:nowrap;max-width:700px">{e(p['date_big'])}</div>
        <div class="i" style="font-size:38px;margin-top:24px">{e(p['time'])}</div>
        <div class="i" style="font-size:32px;margin-top:64px">{e(p['register'])}</div>
      </div>
      {picto(p, 'left:350px;top:500px', 380, 220, True)}
      {mark('left:26px;bottom:30px')}
    </div>"""

def s2_datum(p):
    c = col(p)
    return f"""<div class="p">
      <div class="b bleed" style="position:absolute;right:-20px;top:-60px;font-size:600px;line-height:1;letter-spacing:-30px;color:{c}">{e(p['day_big'])}</div>
      <div class="caps" style="position:absolute;left:80px;top:90px">{e(p['kicker'])}</div>
      <div class="b" style="position:absolute;left:76px;top:136px;font-size:88px;line-height:1">{e(p['month_big'])}</div>
      <div style="position:absolute;left:80px;right:80px;top:650px">
        <div class="head fit" style="font-size:96px;letter-spacing:-1px;line-height:.95">{e(p['title'])}</div>
        <div class="i" style="font-size:40px;margin-top:26px;color:{SOFT}">{e(p['sub'])}</div>
      </div>
      <div style="position:absolute;left:0;right:0;bottom:0;height:230px;background:{c};color:{on(c)};padding:50px 80px;display:flex;justify-content:space-between;align-items:flex-start">
        <div style="font-size:36px;line-height:1.4">{e(p['time'])}<br>{e(p['place'])}</div>
        <div class="i" style="font-size:32px;line-height:1.45;text-align:right">{e(p['register']).replace(', ','<br>',1)}</div>
      </div>
      {picto(p, 'left:80px;top:300px', 360, 300)}
      {mark('right:80px;bottom:280px')}
    </div>"""

def s3_farbfeld(p):
    c = col(p)
    return f"""<div class="p">
      <div style="position:absolute;left:0;right:0;top:0;height:760px;background:{c};color:{on(c)};padding:96px 80px 0">
        <div class="caps">{e(p['kicker'])}</div>
        <div class="head fit" style="font-size:100px;margin-top:30px;letter-spacing:-1px;line-height:.95">{e(p['title'])}</div>
        <div class="i" style="font-size:40px;margin-top:34px">{e(p['sub'])}</div>
      </div>
      {picto(p, 'right:70px;top:565px', 380, 185, True)}
      {arcade(c, 733)}
      <div style="position:absolute;left:80px;right:80px;top:950px;display:flex;align-items:flex-end;justify-content:space-between;gap:30px">
        <div class="b fit" style="font-size:116px;line-height:.9;letter-spacing:-3px;white-space:nowrap">{e(p['date_big'])}</div>
        <div style="font-size:34px;line-height:1.4;text-align:right;white-space:nowrap">{p['time_html']}</div>
      </div>
      <div class="i" style="position:absolute;left:80px;bottom:60px;font-size:32px">{e(p['register'])}</div>
      {mark('right:80px;bottom:50px')}
    </div>"""

# ---------- Variants (same building blocks, different arrangement; Paul 4.12.) ----------
def s1b_bogen_seite(p):
    """S1 variant: tall arch on the right holding date and times, headline on cream to the left/below,
    pictogram on cream in the category colour."""
    c = col(p)
    return f"""<div class="p">
      <div style="position:absolute;left:560px;right:80px;top:0;height:900px;background:{c};color:{on(c)};border-radius:0 0 220px 220px;
                  display:flex;flex-direction:column;align-items:center;justify-content:flex-end;text-align:center;padding:0 24px 96px">
        <div class="caps">{e(p['kicker'])}</div>
        <div class="b fit" style="font-size:112px;line-height:1;margin-top:22px;letter-spacing:-3px;white-space:nowrap;max-width:390px">{e(p['date_big'])}</div>
        <div class="i" style="font-size:34px;margin-top:20px;line-height:1.35">{e(p['time'])}</div>
      </div>
      {picto(p, 'left:80px;top:120px', 400, 300)}
      <div class="head fit" style="position:absolute;left:80px;right:540px;top:470px;font-size:96px;line-height:.98">{e(p['head1'])}<br>{e(p['head2'])}</div>
      <div style="position:absolute;left:80px;right:80px;top:1000px;border-top:3px solid {c};padding-top:34px">
        <div class="i" style="font-size:38px">{e(p['register'])}</div>
      </div>
      {mark('right:80px;bottom:60px')}
    </div>"""

def s2b_datum_unten(p):
    """S2 variant: colour band on top with time, place and registration; huge day number bleeding
    out at the bottom left; title in the middle."""
    c = col(p)
    return f"""<div class="p">
      <div style="position:absolute;left:0;right:0;top:0;height:250px;background:{c};color:{on(c)};padding:64px 80px 0;display:flex;justify-content:space-between;align-items:flex-start">
        <div style="font-size:36px;line-height:1.4">{e(p['time'])}<br>{e(p['place'])}</div>
        <div class="i" style="font-size:32px;line-height:1.45;text-align:right">{e(p['register']).replace(', ','<br>',1)}</div>
      </div>
      <div class="caps" style="position:absolute;left:80px;top:330px">{e(p['kicker'])}</div>
      <div style="position:absolute;left:80px;right:80px;top:390px">
        <div class="head fit" style="font-size:100px;letter-spacing:-1px;line-height:.95">{e(p['title'])}</div>
        <div class="i" style="font-size:40px;margin-top:26px;color:{SOFT}">{e(p['sub'])}</div>
      </div>
      <div class="b bleed" style="position:absolute;left:40px;bottom:-90px;font-size:540px;line-height:1;letter-spacing:-28px;color:{c}">{e(p['day_big'])}</div>
      <div class="b" style="position:absolute;right:80px;bottom:300px;font-size:88px;line-height:1">{e(p['month_big'])}</div>
      {picto(p, 'right:80px;top:700px', 320, 240)}
      {mark('right:80px;bottom:60px')}
    </div>"""

def s3b_farbfeld_unten(p):
    """S3 variant: title and date on cream at the top, the colour field rises from the bottom
    behind a row of arcade arches; pictogram and times inside the field."""
    c = col(p); t = on(c)
    return f"""<div class="p">
      <div style="position:absolute;left:80px;right:80px;top:96px">
        <div class="caps">{e(p['kicker'])}</div>
        <div class="head fit" style="font-size:104px;margin-top:30px;letter-spacing:-1px;line-height:.95">{e(p['title'])}</div>
        <div class="i" style="font-size:40px;margin-top:30px;color:{SOFT}">{e(p['sub'])}</div>
      </div>
      <div style="position:absolute;left:0;right:0;top:760px;bottom:0;background:{c}"></div>
      {arcade(c, 642)}
      <div style="position:absolute;left:80px;right:80px;top:820px;color:{t}">
        <div class="b fit" style="font-size:132px;line-height:.9;letter-spacing:-3px;white-space:nowrap">{e(p['date_big'])}</div>
        <div style="font-size:36px;line-height:1.4;margin-top:26px">{p['time_html']}</div>
        <div class="i" style="font-size:32px;margin-top:22px">{e(p['register'])}</div>
      </div>
      {picto(p, 'right:80px;top:880px', 330, 230, True)}
      {mark('right:80px;bottom:50px')}
    </div>"""

# ---------- Weekly overview -----------------------------------------------------
def w1_liste(p):
    rows = "".join(f"""<div style="display:flex;gap:44px;align-items:center">
          <div style="width:160px;height:200px;flex:none;background:{CAT[it['cat']]};color:{on(CAT[it['cat']])};border-radius:80px 80px 0 0;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;padding-bottom:18px">
            <div class="caps" style="font-size:26px">{e(it['wd'])}</div><div class="b" style="font-size:84px;line-height:1">{e(it['d'])}</div></div>
          <div style="min-width:0;flex:1"><div class="b fit" style="font-size:54px;line-height:1.05">{e(it['title'])}</div>
               <div class="i" style="font-size:32px;margin-top:12px;color:{SOFT}">{e(it['meta'])}</div></div></div>""" for it in p["items"])
    return f"""<div class="p">
      <div class="caps" style="position:absolute;left:80px;top:80px">{e(p['range'])}</div>
      <div class="head fit" style="position:absolute;left:76px;right:80px;top:124px;font-size:132px">Upcoming</div>
      <div style="position:absolute;left:80px;right:80px;top:380px;display:flex;flex-direction:column;gap:{p.get('gap',64)}px">{rows}</div>
      {mark('left:80px;bottom:56px')}
    </div>"""

def w2_woche(p):
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    cols = ""
    for i, d in enumerate(p["week"]):
        hit = next((it for it in p["items"] if it["d"] == d), None)
        sty = f"background:{CAT[hit['cat']]};color:{on(CAT[hit['cat']])}" if hit else f"border:2px solid #C9BFAE;border-bottom:none;color:{MUTE}"
        cols += f'<div style="flex:1;height:220px;{sty};border-radius:60px 60px 0 0;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;padding-bottom:14px"><div class="caps" style="font-size:22px;letter-spacing:2px">{days[i]}</div><div class="b" style="font-size:52px;line-height:1">{d}</div></div>'
    rows = "".join(f'''<div style="display:flex;gap:32px;align-items:flex-start">
          <div style="width:40px;height:52px;flex:none;margin-top:4px;background:{CAT[it['cat']]};border-radius:20px 20px 0 0"></div>
          <div style="min-width:0;flex:1"><div class="b fit" style="font-size:50px;line-height:1.1">{e(it["title"])}</div>
          <div class="i" style="font-size:32px;color:{SOFT}">{e(it["meta"])}</div></div></div>''' for it in p["items"])
    return f"""<div class="p">
      <div class="caps" style="position:absolute;left:80px;top:80px">{e(p['range'])}</div>
      <div class="head fit" style="position:absolute;left:76px;right:80px;top:124px;font-size:116px">Upcoming<br>Events</div>
      <div style="position:absolute;left:80px;right:80px;top:440px;display:flex;gap:12px;align-items:flex-end;border-bottom:2px solid {INK}">{cols}</div>
      <div style="position:absolute;left:80px;right:80px;top:740px;display:flex;flex-direction:column;gap:44px">{rows}</div>
      {mark('right:80px;bottom:56px')}
    </div>"""

def w3_baender(p):
    bands = "".join(f"""<div style="flex:1;background:{CAT[it['cat']]};color:{on(CAT[it['cat']])};display:flex;align-items:center;padding:0 80px;gap:44px">
          <div style="width:170px;flex:none"><div class="caps" style="font-size:26px">{e(it['wd'])}</div><div class="b" style="font-size:92px;line-height:.95">{e(it['d'])}<span style="font-size:40px"> {e(it['m'])}</span></div></div>
          <div style="min-width:0;flex:1"><div class="b fit" style="font-size:54px;line-height:1.05">{e(it['title'])}</div><div class="i" style="font-size:32px;margin-top:10px">{e(it['meta'])}</div></div></div>""" for it in p["items"])
    return f"""<div class="p" style="display:flex;flex-direction:column">
      <div style="height:320px;flex:none;padding:80px 80px 0">
        <div class="caps">{e(p['range'])}</div>
        <div class="head fit" style="font-size:132px;margin-top:18px">Upcoming</div>
      </div>
      <div style="flex:1;display:flex;flex-direction:column">{bands}</div>
      <div style="height:100px;flex:none;display:flex;align-items:center;justify-content:space-between;padding:0 80px">
        <span class="i" style="font-size:30px">All links in bio</span>{mark('position:static', 84)}</div>
    </div>"""

LAYOUTS = {"S1": s1_bogen, "S2": s2_datum, "S3": s3_farbfeld, "S1b": s1b_bogen_seite, "S2b": s2b_datum_unten, "S3b": s3b_farbfeld_unten, "W1": w1_liste, "W2": w2_woche, "W3": w3_baender}
try:  # approved and experimental concepts built from kit.py
    from concepts import build_concepts
    LAYOUTS.update(build_concepts(globals()))
except ImportError:
    pass

# Shrink every .fit element until its content (longest word, or a nowrap line) fits its box.
FIT_JS = """() => {
  const bad = [];
  for (const t of document.querySelectorAll('.fit')) {
    let fs = parseFloat(getComputedStyle(t).fontSize);
    const min = fs * 0.55;
    while (t.scrollWidth > t.clientWidth + 1 && fs > min) { fs -= 2; t.style.fontSize = fs + 'px'; }
    if (t.scrollWidth > t.clientWidth + 1) bad.push(t.textContent.trim());
  }
  // a pictogram must not touch any visible text (measured on the text itself, not its box)
  const textRects = [];
  const walker = document.createTreeWalker(document.querySelector('.p'), NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    const n = walker.currentNode;
    if (!n.textContent.trim() || n.parentElement.closest('.picto') || n.parentElement.closest('svg')) continue;
    const r = document.createRange(); r.selectNodeContents(n);
    const fs = parseFloat(getComputedStyle(n.parentElement).fontSize);
    for (const q of r.getClientRects()) {   // glyph band: about 0.72 em around the line's middle
      const mid = (q.top + q.bottom) / 2, h = fs * 0.36;
      textRects.push([{left: q.left, right: q.right, top: mid - h, bottom: mid + h}, n.textContent.trim()]);
    }
  }
  for (const pic of document.querySelectorAll('.picto')) {
    // bounds of what is actually drawn, not of the slot
    let r = null;
    for (const g of pic.querySelectorAll('svg > *')) {
      const b = g.getBoundingClientRect();
      r = r ? {left: Math.min(r.left, b.left), top: Math.min(r.top, b.top), right: Math.max(r.right, b.right), bottom: Math.max(r.bottom, b.bottom)} : b;
    }
    if (!r) continue;
    const pad = 12;
    for (const [t, txt] of textRects) {
      if (t.left < r.right + pad && t.right > r.left - pad && t.top < r.bottom + pad && t.bottom > r.top - pad) {
        pic.remove(); bad.push('picto removed: overlaps ' + txt.slice(0, 30)); break; }
    }
  }
  // no text may sit on other text
  for (let i = 0; i < textRects.length; i++) for (let j = i + 1; j < textRects.length; j++) {
    const [a, ta] = textRects[i], [b, tb] = textRects[j];
    if (ta === tb) continue;
    if (a.left < b.right - 2 && a.right > b.left + 2 && a.top < b.bottom - 2 && a.bottom > b.top + 2)
      bad.push('text overlap: ' + ta.slice(0, 20) + ' / ' + tb.slice(0, 20));
  }
  const p = document.querySelector('.p').getBoundingClientRect();
  for (const el of document.querySelectorAll('.p *')) {
    if (el.closest('svg') || el.closest('.bleed') || !el.textContent.trim() || el.children.length) continue;
    const r = el.getBoundingClientRect();
    if (r.right > p.right + 1 || r.left < p.left - 1) bad.push('edge: ' + el.textContent.trim());
  }
  return bad;
}"""

def render(posts, out):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    problems = {}
    with sync_playwright() as pw:
        exe = "/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else None
        b = pw.chromium.launch(executable_path=exe, args=["--no-sandbox"])
        for p in posts:
            pg = b.new_page(viewport={"width": 1080, "height": 1350})
            pg.set_content(f"<html lang='en'><head><meta charset='utf-8'><style>{CSS}</style></head><body>{LAYOUTS[p['layout']](p)}</body></html>")
            pg.wait_for_timeout(150)
            bad = pg.evaluate(FIT_JS)
            if bad: problems[p["id"]] = bad
            png = out / f"{p['id']}.png"
            pg.screenshot(path=str(png), clip={"x": 0, "y": 0, "width": 1080, "height": 1350})
            post = Image.open(png).convert("RGB"); post.save(out / f"{p['id']}.jpg", quality=93); png.unlink(); pg.close()
            # story version: the post centred on cream, 1080 x 1920
            story = Image.new("RGB", (1080, 1920), (243, 236, 221)); story.paste(post, (0, 285))
            story.save(out / f"{p['id']}_story.jpg", quality=93)
        b.close()
    return problems

if __name__ == "__main__":
    probs = render(json.loads(Path(sys.argv[1]).read_text()), sys.argv[2])
    print("overflow:", probs or "none")
