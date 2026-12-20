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
    """S1 Bogen: headline on top, the arch fills the rest of the page (it moves down with longer headlines)."""
    c = col(p)
    n = len(p['head1']) + len(p['head2'])
    hs = 128 if n <= 26 else 104 if n <= 40 else 88   # longer headlines get smaller so the arch keeps its room
    pic = picto(p, 'position:relative;left:0;top:0;margin-bottom:14px', 340, 170, True) if p.get('picto') else ''
    return f"""<div class="p">
      <div style="position:absolute;left:80px;right:80px;top:80px;bottom:0;display:flex;flex-direction:column">
        <div class="head fit" style="font-size:{hs}px;padding-bottom:40px;flex:none">{e(p['head1'])}<br>{e(p['head2'])}</div>
        <div style="flex:1;margin:0 70px;min-height:560px;background:{c};color:{on(c)};border-radius:390px 390px 0 0;
                    display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:60px 30px 40px">
          {pic}
          <div class="caps">{e(p['kicker'])}</div>
          <div class="b fit" style="font-size:128px;line-height:1;margin-top:24px;letter-spacing:-3px;white-space:nowrap;max-width:700px">{e(p['date_big'])}</div>
          <div class="i" style="font-size:38px;margin-top:24px">{e(p['time'])}</div>
          <div class="i" style="font-size:32px;margin-top:40px">{e(p['register'])}</div>
        </div>
      </div>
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

# ---------- More single-post layouts (Paul, 4.12.: about nine, clearly different, one brand) ----------
# All use the same fields: kicker, title, sub, day_big, month_big, date_big, time, place, register, picto (+ cat/color).
# Brand constants everywhere: cream, ink, one category colour, LM Roman, arch/arcade motif, round stamp logo.

def s4_fenster(p):
    """S4 Fenster: the whole page in the category colour; a cream arch window in the middle holds
    the pictogram; title below on the colour, date top left."""
    c = col(p); t = on(c)
    return f"""<div class="p" style="background:{c};color:{t}">
      <div class="caps" style="position:absolute;left:80px;top:80px">{e(p['kicker'])}</div>
      <div style="position:absolute;right:80px;top:70px;text-align:right">
        <div class="b" style="font-size:96px;line-height:.9;letter-spacing:-2px">{e(p['day_big'])}</div>
        <div class="b" style="font-size:48px;line-height:1">{e(p['month_big'])}</div></div>
      <div style="position:absolute;left:270px;right:270px;top:170px;height:470px;background:{CREAM};border-radius:270px 270px 0 0"></div>
      {picto(p, 'left:330px;top:300px', 420, 300)}
      <div style="position:absolute;left:80px;right:80px;top:690px;text-align:center">
        <div class="head fit" style="font-size:92px;line-height:.95">{e(p['title'])}</div>
        <div class="i" style="font-size:38px;margin-top:24px">{e(p.get('sub'))}</div>
        <div style="font-size:36px;margin-top:40px;line-height:1.4">{e(p['time'])}, {e(p['place'])}</div>
        <div class="i" style="font-size:32px;margin-top:14px">{e(p['register'])}</div>
      </div>
      {mark('right:60px;bottom:50px', 100)}
    </div>"""

def s5_ticket(p):
    """S5 Ticket: an admission ticket on cream; stub on the left with the date, perforation,
    title and details on the right; pictogram above the ticket."""
    c = col(p); t = on(c)
    dots = "".join(f'<div style="width:14px;height:14px;border-radius:7px;background:{CREAM}"></div>' for _ in range(18))
    return f"""<div class="p">
      <div class="caps" style="position:absolute;left:80px;top:90px">{e(p['kicker'])}</div>
      {picto(p, 'right:80px;top:70px', 380, 260)}
      <div style="position:absolute;left:60px;right:60px;top:350px;height:760px;display:flex;border-radius:36px;overflow:hidden">
        <div style="width:300px;background:{c};color:{t};display:flex;flex-direction:column;align-items:center;justify-content:center">
          <div class="b" style="font-size:150px;line-height:.9;letter-spacing:-4px">{e(p['day_big'])}</div>
          <div class="b" style="font-size:60px;margin-top:10px">{e(p['month_big'])}</div></div>
        <div style="width:14px;background:{c};display:flex;flex-direction:column;justify-content:space-around;align-items:center">{dots}</div>
        <div style="flex:1;border:4px solid {c};border-left:none;border-radius:0 36px 36px 0;padding:56px 48px;display:flex;flex-direction:column;justify-content:space-between">
          <div><div class="head fit" style="font-size:72px;line-height:.95">{e(p['title'])}</div>
            <div class="i" style="font-size:34px;margin-top:20px;color:{SOFT}">{e(p.get('sub'))}</div></div>
          <div><div style="font-size:34px;line-height:1.4">{e(p['time'])}<br>{e(p['place'])}</div>
            <div class="i" style="font-size:32px;margin-top:16px">{e(p['register'])}</div></div>
        </div>
      </div>
      {mark('left:80px;bottom:60px')}
    </div>"""

def s6_kalender(p):
    """S6 Kalenderblatt: a tear-off calendar sheet with a colour header (month), a huge day,
    and the title beneath the sheet."""
    c = col(p); t = on(c)
    return f"""<div class="p">
      <div style="position:absolute;left:440px;right:80px;top:80px;height:600px;background:#FBF7EE;border:4px solid {INK};border-radius:28px;overflow:hidden">
        <div style="height:150px;background:{c};color:{t};display:flex;align-items:center;justify-content:center;border-bottom:4px solid {INK}">
          <div class="caps" style="font-size:44px;letter-spacing:8px">{e(p['month_big'])}</div></div>
        <div class="b" style="font-size:330px;line-height:440px;text-align:center;letter-spacing:-12px">{e(p['day_big'])}</div>
      </div>
      <div style="position:absolute;left:520px;top:58px;width:24px;height:52px;border-radius:12px;background:{INK}"></div>
      <div style="position:absolute;right:160px;top:58px;width:24px;height:52px;border-radius:12px;background:{INK}"></div>
      <div style="position:absolute;left:80px;right:80px;top:740px">
        <div class="caps">{e(p['kicker'])}</div>
        <div class="head fit" style="font-size:96px;margin-top:20px;line-height:.95">{e(p['title'])}</div>
        <div class="i" style="font-size:38px;margin-top:22px;color:{SOFT}">{e(p.get('sub'))}</div>
      </div>
      <div style="position:absolute;left:80px;right:250px;bottom:70px;font-size:34px;line-height:1.45">{e(p['time'])}, {e(p['place'])}<br><span class="i">{e(p['register'])}</span></div>
      {picto(p, 'left:80px;top:200px', 300, 300)}
      {mark('right:80px;bottom:60px')}
    </div>"""

def s7_giebel(p):
    """S7 Giebel: the Prinzipalmarkt skyline. A row of stepped-gable houses in the colour along the
    bottom; the tallest house carries the date. Title on cream above, details on one line."""
    c = col(p); t = on(c)
    # stepped gables (x, width, height); the third house is the big one with the date
    houses = [(40, 190, 330), (240, 170, 280), (420, 330, 520), (760, 150, 300), (920, 120, 250)]
    def gable(x, w, h):
        st = w / 6; top = 1350 - h; s1 = 70
        pts = [(x, 1350), (x, top + 2 * s1), (x + st, top + 2 * s1), (x + st, top + s1), (x + 2 * st, top + s1), (x + 2 * st, top),
               (x + w - 2 * st, top), (x + w - 2 * st, top + s1), (x + w - st, top + s1), (x + w - st, top + 2 * s1), (x + w, top + 2 * s1), (x + w, 1350)]
        return '<polygon points="' + " ".join(f"{a:.0f},{b:.0f}" for a, b in pts) + f'" fill="{c}"/>'
    svg = '<svg width="1080" height="1350" style="position:absolute;left:0;top:0">' + "".join(gable(*hh) for hh in houses) + "</svg>"
    return f"""<div class="p">
      {svg}
      <div style="position:absolute;left:80px;right:210px;top:90px">
        <div class="caps">{e(p['kicker'])}</div>
        <div class="head fit" style="font-size:100px;margin-top:24px;line-height:.95">{e(p['title'])}</div>
        <div class="i" style="font-size:38px;margin-top:22px;color:{SOFT}">{e(p.get('sub'))}</div>
        <div style="font-size:34px;line-height:1.45;margin-top:44px;max-width:520px">{e(p['place'])}<br><span class="i">{e(p['register'])}</span></div>
      </div>
      <div style="position:absolute;left:420px;width:330px;top:1010px;text-align:center;color:{t}">
        <div class="b" style="font-size:132px;line-height:.9;letter-spacing:-4px">{e(p['day_big'])}</div>
        <div class="b" style="font-size:56px;line-height:1.1">{e(p['month_big'])}</div>
        <div class="i" style="font-size:30px;margin-top:12px">{e(p['time'])}</div></div>
      {picto(p, 'right:80px;top:560px', 300, 220)}
      {mark('right:80px;top:80px', 100)}
    </div>"""

def s8_arkaden(p):
    """S8 Arkaden-Trio: three tall arches like the Prinzipalmarkt facade across the lower half,
    one fact in each (date, time, place); title and pictogram above."""
    c = col(p); t = on(c)
    def arc(top, body):
        return (f'<div style="flex:1;background:{c};color:{t};border-radius:140px 140px 0 0;padding:80px 18px 0;'
                f'display:flex;flex-direction:column;align-items:center;text-align:center">{body}</div>')
    return f"""<div class="p">
      <div style="position:absolute;left:80px;right:460px;top:90px">
        <div class="caps">{e(p['kicker'])}</div>
        <div class="head fit" style="font-size:92px;margin-top:22px;line-height:.95">{e(p['title'])}</div>
        <div class="i" style="font-size:36px;margin-top:20px;color:{SOFT}">{e(p.get('sub'))}</div>
      </div>
      {picto(p, 'right:80px;top:110px', 340, 300)}
      <div style="position:absolute;left:60px;right:60px;top:640px;bottom:150px;display:flex;gap:24px">
        {arc(0, f'<div class="b" style="font-size:120px;line-height:.9;letter-spacing:-3px">{e(p["day_big"])}</div><div class="b" style="font-size:52px">{e(p["month_big"])}</div>')}
        {arc(0, f'<div class="caps" style="font-size:26px">When</div><div style="font-size:36px;margin-top:20px;line-height:1.35">{e(p["time"])}</div>')}
        {arc(0, f'<div class="caps" style="font-size:26px">Where</div><div style="font-size:36px;margin-top:20px;line-height:1.35">{e(p["place"])}</div>')}
      </div>
      <div style="position:absolute;left:60px;right:60px;bottom:146px;height:4px;background:{INK}"></div>
      <div class="i" style="position:absolute;left:80px;bottom:70px;font-size:34px">{e(p['register'])}</div>
      {mark('right:80px;bottom:26px', 100)}
    </div>"""

def s9_kreis(p):
    """S9 Kreis: a big circle in the category colour (sun / stamp) with the date, cut by the right
    page edge; title bottom left, pictogram in the open space."""
    c = col(p); t = on(c)
    return f"""<div class="p">
      <div style="position:absolute;right:-220px;top:-160px;width:900px;height:900px;border-radius:50%;background:{c}"></div>
      <div style="position:absolute;right:120px;top:150px;width:460px;text-align:center;color:{t}">
        <div class="caps">{e(p['kicker'])}</div>
        <div class="b" style="font-size:220px;line-height:.9;letter-spacing:-8px;margin-top:20px">{e(p['day_big'])}</div>
        <div class="b" style="font-size:72px;line-height:1">{e(p['month_big'])}</div>
        <div class="i" style="font-size:34px;margin-top:24px">{e(p['time'])}</div>
      </div>
      {picto(p, 'left:80px;top:120px', 300, 260)}
      <div style="position:absolute;left:80px;right:80px;top:820px">
        <div class="head fit" style="font-size:100px;line-height:.95">{e(p['title'])}</div>
        <div class="i" style="font-size:38px;margin-top:22px;color:{SOFT}">{e(p.get('sub'))}</div>
      </div>
      <div style="position:absolute;left:80px;right:260px;bottom:70px;font-size:34px;line-height:1.45">{e(p['place'])}<br><span class="i">{e(p['register'])}</span></div>
      {mark('right:80px;bottom:60px')}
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

LAYOUTS = {"S1": s1_bogen, "S2": s2_datum, "S3": s3_farbfeld, "S4": s4_fenster, "S5": s5_ticket, "S6": s6_kalender, "S7": s7_giebel, "S8": s8_arkaden, "S9": s9_kreis, "W1": w1_liste, "W2": w2_woche, "W3": w3_baender}
from story import make_story  # story version of a post
from compose import build as _build_compose, GAP_JS  # free composition from building blocks (layout "C")
LAYOUTS["C"] = _build_compose(globals())
try:  # approved and experimental concepts built from kit.py
    from concepts import build_concepts
    LAYOUTS.update({k: v for k, v in build_concepts(globals()).items() if k not in LAYOUTS})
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
    """Render posts. A post with "slides" (list of {"blocks": [...], optional "bg", "picto"}) becomes a carousel:
    <id>_slide1.jpg, <id>_slide2.jpg, ... ; <id>.jpg is a copy of slide 1 (the cover) and the story is made from it."""
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    problems = {}
    with sync_playwright() as pw:
        exe = "/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else None
        b = pw.chromium.launch(executable_path=exe, args=["--no-sandbox"])
        for p in posts:
            pages = ([dict(p, blocks=s["blocks"], bg=s.get("bg", p.get("bg")), picto=s.get("picto", p.get("picto"))) for s in p["slides"]]
                     if p.get("slides") else [p])
            imgs = []
            for i, q in enumerate(pages, 1):
                pg = b.new_page(viewport={"width": 1080, "height": 1350})
                pg.set_content(f"<html lang='en'><head><meta charset='utf-8'><style>{CSS}</style></head><body>{LAYOUTS[q['layout']](q)}</body></html>")
                pg.wait_for_timeout(150)
                bad = pg.evaluate(FIT_JS) + (pg.evaluate(GAP_JS) if q['layout'] == 'C' else [])
                if bad: problems[p["id"] + (f" slide {i}" if len(pages) > 1 else "")] = bad
                png = out / f"{p['id']}_{i}.png"
                pg.screenshot(path=str(png), clip={"x": 0, "y": 0, "width": 1080, "height": 1350})
                im = Image.open(png).convert("RGB"); png.unlink(); pg.close(); imgs.append(im)
                if len(pages) > 1: im.save(out / f"{p['id']}_slide{i}.jpg", quality=93)
            imgs[0].save(out / f"{p['id']}.jpg", quality=93)
            # story version (Paul, 5.12.): the post (the cover, for carousels) as a framed card on cream with an arch in the post colour
            make_story(imgs[0], col(p)).save(out / f"{p['id']}_story.jpg", quality=93)
        b.close()
    return problems

if __name__ == "__main__":
    probs = render(json.loads(Path(sys.argv[1]).read_text()), sys.argv[2])
    print("overflow:", probs or "none")
