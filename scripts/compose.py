"""Free composition (layout "C"): every post is laid out individually from the house building blocks.

Paul, 4.12.: no fixed templates. The designer composes a new, fitting arrangement for each post from
these blocks. The brand stays the same (cream, ink, one palette colour, LM Roman, arch motif, stamp);
the arrangement never repeats. The renderer checks the result (see render.py FIT_JS + gap check).

Post data: {"id", "layout": "C", "color": "#8CA392", "picto": [...], "blocks": [ ... ]}
Coordinates in px on the 1080 x 1350 page (x, y = top left). Colours: "accent" (the post colour),
"cream", "ink", "soft" or a hex from the palette. Every block is optional and can appear several times.

Shapes
  {"b": "field",  "x","y","w","h", "color": "accent", "r": 0}           rectangle (r = corner radius)
  {"b": "arch",   "x","y","w","h", "color": "accent", "dir": "up"}       arch; dir "up" = round top (Prinzipalmarkt), "down" = round bottom
  {"b": "circle", "cx","cy","r", "color": "accent"}                      may be cut by the page edge
  {"b": "arcade", "y", "n": 9, "color": "accent"}                        row of outlined arches across the page
  {"b": "gables", "base": 1350, "houses": [[x, w, h], ...], "color": "accent"}  Münster stepped gables standing on base
  {"b": "rule",   "x","y","w", "t": 4, "color": "ink"}                   horizontal line
  {"b": "dots",   "x","y","h", "n": 16, "color": "cream"}                ticket perforation (vertical)
  {"b": "calendar", "x","y","w","h", "month", "day", "color": "accent"}  tear-off calendar sheet
Content
  {"b": "text", "x","y","w", "role": "kicker|head|sub|meta|date|big", "text", "size", "align": "left|center|right", "color": "ink|soft|on|cream"}
      head: bold caps, auto-shrinks to fit w; date: bold; big: huge bold number (may bleed over the edge with "bleed": true)
      sub/meta: italic; kicker: small caps. "\\n" = line break.
  {"b": "stack", "x","y","w", "gap": 24, "align": "left", "items": [text blocks without x/y/w]}   text that flows downwards
  {"b": "picto", "x","y","w","h", "on_color": false, "items": [...]}     the post's pictogram (from "picto"); "items" = own small pictogram
  {"b": "logo",  "x","y", "size": 110}                                   the round stamp; exactly once per post
"""
import html, re

ROLE = {  # default size, css
    "kicker": (30, "font-family:'LM Roman Caps 10';letter-spacing:3px"),
    "head":   (104, "font-weight:700;text-transform:uppercase;line-height:.95;letter-spacing:-1px"),
    "sub":    (40, "font-style:italic;line-height:1.3"),
    "meta":   (35, "line-height:1.4"),
    "date":   (120, "font-weight:700;line-height:.95;letter-spacing:-3px;white-space:nowrap"),
    "big":    (420, "font-weight:700;line-height:.85;letter-spacing:-12px;white-space:nowrap"),
    "display": (120, "font-style:italic;line-height:.98;letter-spacing:-2px"),
}
e = lambda s: html.escape(re.sub(r"\s*·\s*", ", ", s or "")).replace("\n", "<br>")


def build(R):
    CREAM, INK, SOFT, col, on, picto, mark = R["CREAM"], R["INK"], R["SOFT"], R["col"], R["on"], R["picto"], R["mark"]
    PH = R.get("PH", 1350)  # page height: 1350 for posts, 1920 for reels
    ROLES = R.get("ROLE", ROLE)  # reels use larger default sizes

    def compose(p):
        acc = col(p)
        C = {"accent": acc, "cream": CREAM, "ink": INK, "soft": SOFT, "on": on(acc)}
        cc = lambda v, d="accent": C.get(v or d, v or C[d])

        def text(t, absolute=True):
            size, css = ROLES[t.get("role", "meta")]
            size = t.get("size", size)
            pos = (f"position:absolute;left:{t['x']}px;top:{t['y']}px;width:{t['w']}px;" if absolute else "")
            cls = "gapchk" + (" glyph" if t.get("role") in ("big", "date", "display") else "") + (" fit" if t.get("role") in ("head", "date") else "") + (" bleed" if t.get("bleed") else "")
            colr = cc(t.get("color"), "ink")
            extra = ""
            if t.get("outline"):   # outlined letters (stroke only)
                extra += f"-webkit-text-stroke:{t['outline']}px {colr};"
                colr = "transparent"
            if t.get("lh"):        # line height override, e.g. 1.15 so descenders of small "date" labels are not clipped
                extra += f"line-height:{t['lh']};"
            if t.get("rotate"):    # rotated text, e.g. -90 for a vertical title along the edge
                extra += f"transform:rotate({t['rotate']}deg);transform-origin:{t.get('origin', 'left top')};"
            return (f'<div class="{cls}" style="{pos}font-size:{size}px;{css};text-align:{t.get("align", "left")};'
                    f'color:{colr};{extra}">{e(t.get("text"))}</div>')

        out = []
        if p.get("bg"):  # page colour: "accent", "ink" or "cream" (default cream)
            out.append(f'<div style="position:absolute;inset:0;background:{cc(p["bg"])}"></div>')
        for b in p["blocks"]:
            k = b["b"]
            if k == "field":
                out.append(f'<div style="position:absolute;left:{b["x"]}px;top:{b["y"]}px;width:{b["w"]}px;height:{b["h"]}px;'
                           f'background:{cc(b.get("color"))};border-radius:{b.get("r", 0)}px"></div>')
            elif k == "arch":
                r = b["w"] / 2
                rad = f"{r}px {r}px 0 0" if b.get("dir", "up") == "up" else f"0 0 {r}px {r}px"
                fill = (f'border:{b["stroke"]}px solid {cc(b.get("color"))};' + ('border-bottom:none;' if b.get("dir", "up") == "up" else 'border-top:none;')
                        if b.get("stroke") else f'background:{cc(b.get("color"))};')
                out.append(f'<div style="position:absolute;box-sizing:border-box;left:{b["x"]}px;top:{b["y"]}px;width:{b["w"]}px;height:{b["h"]}px;'
                           f'{fill}border-radius:{rad}"></div>')
            elif k == "circle":
                out.append(f'<div style="position:absolute;left:{b["cx"]-b["r"]}px;top:{b["cy"]-b["r"]}px;width:{2*b["r"]}px;'
                           f'height:{2*b["r"]}px;border-radius:50%;background:{cc(b.get("color"))}"></div>')
            elif k == "arcade":
                n = b.get("n", 9); aw = 1080 / n
                d = " ".join(f"M{i*aw+10:.0f} 118 V56 A50 50 0 0 1 {(i+1)*aw-10:.0f} 56 V118" for i in range(n))
                out.append(f'<svg width="1080" height="118" style="position:absolute;left:0;top:{b["y"]}px"><path d="{d}" fill="none" '
                           f'stroke="{cc(b.get("color"))}" stroke-width="4"/></svg>')
            elif k == "gables":
                base = b.get("base", PH); polys = []
                for x, w, h in b["houses"]:
                    st, top, s1 = w / 6, base - h, 70
                    pts = [(x, base), (x, top + 2*s1), (x + st, top + 2*s1), (x + st, top + s1), (x + 2*st, top + s1), (x + 2*st, top),
                           (x + w - 2*st, top), (x + w - 2*st, top + s1), (x + w - st, top + s1), (x + w - st, top + 2*s1), (x + w, top + 2*s1), (x + w, base)]
                    polys.append('<polygon points="' + " ".join(f"{a:.0f},{c:.0f}" for a, c in pts) + f'" fill="{cc(b.get("color"))}"/>')
                out.append(f'<svg width="1080" height="{PH}" style="position:absolute;left:0;top:0">' + "".join(polys) + "</svg>")
            elif k == "rule":
                out.append(f'<div class="lineck" style="position:absolute;left:{b["x"]}px;top:{b["y"]}px;width:{b["w"]}px;height:{b.get("t", 4)}px;background:{cc(b.get("color"), "ink")}"></div>')
            elif k == "dots":
                n = b.get("n", 16)
                dots = "".join(f'<div style="width:14px;height:14px;border-radius:7px;background:{cc(b.get("color"), "cream")}"></div>' for _ in range(n))
                out.append(f'<div style="position:absolute;left:{b["x"]}px;top:{b["y"]}px;height:{b["h"]}px;display:flex;flex-direction:column;justify-content:space-around">{dots}</div>')
            elif k == "calendar":
                w, h = b["w"], b["h"]; hd = round(h * .25)
                out.append(f'''<div style="position:absolute;left:{b["x"]}px;top:{b["y"]}px;width:{w}px;height:{h}px;background:#FBF7EE;border:4px solid {INK};border-radius:24px;overflow:hidden">
                  <div style="height:{hd}px;background:{cc(b.get("color"))};border-bottom:4px solid {INK};display:flex;align-items:center;justify-content:center">
                    <div style="font-family:'LM Roman Caps 10';letter-spacing:8px;font-size:{round(hd*.3)}px;color:{on(cc(b.get('color')))}">{e(b["month"])}</div></div>
                  <div class="gapchk" style="font-weight:700;font-size:{round((h-hd)*.72)}px;line-height:{h-hd}px;text-align:center;letter-spacing:-8px">{e(b["day"])}</div></div>
                  <div style="position:absolute;left:{b["x"]+w*.18:.0f}px;top:{b["y"]-22}px;width:22px;height:50px;border-radius:11px;background:{INK}"></div>
                  <div style="position:absolute;left:{b["x"]+w*.82-22:.0f}px;top:{b["y"]-22}px;width:22px;height:50px;border-radius:11px;background:{INK}"></div>''')
            elif k == "badge":   # round sticker with one to three short lines, may be tilted
                r = b["r"]; c = cc(b.get("color")); tc = cc(b.get("text_color"), "on") if b.get("text_color") else on(c)
                lines = "".join(f'<div style="font-size:{sz}px;{ROLE[rl][1]};line-height:1.05">{e(tx)}</div>'
                                for tx, rl, sz in [(l.get("text"), l.get("role", "kicker"), l.get("size", ROLE[l.get("role", "kicker")][0])) for l in b["lines"]])
                out.append(f'<div class="gapchk badge" style="position:absolute;left:{b["cx"]-r}px;top:{b["cy"]-r}px;width:{2*r}px;height:{2*r}px;border-radius:50%;'
                           f'background:{c};color:{tc};display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;gap:6px;'
                           f'transform:rotate({b.get("rotate", 0)}deg)">{lines}</div>')
            elif k == "pattern":  # tiled house motif inside a rectangle: small arches, dots or gables
                m, sz, g = b.get("motif", "arch"), b.get("size", 64), b.get("gap", 24)
                c = cc(b.get("color")); cells = []
                for j in range(int(b["h"] // (sz + g)) + 1):
                    for i in range(int(b["w"] // (sz + g)) + 1):
                        x0, y0 = i * (sz + g), j * (sz + g)
                        if x0 + sz > b["w"] or y0 + sz > b["h"]: continue
                        if m == "arch":
                            cells.append(f'<path d="M{x0} {y0+sz} V{y0+sz/2} A{sz/2} {sz/2} 0 0 1 {x0+sz} {y0+sz/2} V{y0+sz} Z" fill="{c}"/>')
                        elif m == "dot":
                            cells.append(f'<circle cx="{x0+sz/2}" cy="{y0+sz/2}" r="{sz/2}" fill="{c}"/>')
                        elif m == "ring":
                            cells.append(f'<path d="M{x0+3} {y0+sz} V{y0+sz/2} A{sz/2-3} {sz/2-3} 0 0 1 {x0+sz-3} {y0+sz/2} V{y0+sz}" fill="none" stroke="{c}" stroke-width="4"/>')
                out.append(f'<svg width="{b["w"]}" height="{b["h"]}" style="position:absolute;left:{b["x"]}px;top:{b["y"]}px">' + "".join(cells) + "</svg>")
            elif k == "month":    # small month calendar, marked days in the post colour
                import calendar as _cal
                w = b["w"]; cw = w / 7; c = cc(b.get("color")); mark_days = set(b.get("days", []))
                weeks = _cal.Calendar(0).monthdayscalendar(b["year"], b["month"])
                head = "".join(f'<div style="width:{cw}px;text-align:center;font-family:\'LM Roman Caps 10\';font-size:{round(cw*.3)}px;letter-spacing:2px;color:{SOFT}">{d}</div>' for d in "MTWTFSS")
                rows = ""
                for wk in weeks:
                    cells = ""
                    for d in wk:
                        on_ = d in mark_days
                        st = (f"background:{c};color:{on(c)};font-weight:700" if on_ else f"color:{cc(b.get('text_color'), 'ink')}")
                        cells += (f'<div style="width:{cw}px;height:{cw}px;display:flex;align-items:center;justify-content:center">'
                                  f'<div style="width:{cw*.84:.0f}px;height:{cw*.84:.0f}px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:{round(cw*.38)}px;{st if d else ""}">{d or ""}</div></div>')
                    rows += f'<div style="display:flex">{cells}</div>'
                out.append(f'<div class="gapchk" style="position:absolute;left:{b["x"]}px;top:{b["y"]}px;width:{w}px">'
                           f'<div style="display:flex;margin-bottom:8px">{head}</div>{rows}</div>')
            elif k == "ticket":   # admission ticket: card with two notches and a perforated stub
                x, y, w, h, n = b["x"], b["y"], b["w"], b["h"], b.get("notch", 34)
                sx = b.get("stub", w - 260); c = cc(b.get("color")); bgc = cc(b.get("bg", "cream"))
                out.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{c};border-radius:{b.get("r", 28)}px"></div>'
                           f'<div style="position:absolute;left:{x+sx-n}px;top:{y-n}px;width:{2*n}px;height:{2*n}px;border-radius:50%;background:{bgc}"></div>'
                           f'<div style="position:absolute;left:{x+sx-n}px;top:{y+h-n}px;width:{2*n}px;height:{2*n}px;border-radius:50%;background:{bgc}"></div>'
                           f'<div style="position:absolute;left:{x+sx-2}px;top:{y+n+16}px;height:{h-2*n-32}px;border-left:5px dashed {bgc}"></div>')
            elif k == "tape":     # tilted band across the page with a repeated short text
                c = cc(b.get("color")); hh = b.get("h", 92); txt = (e(b["text"]) + "&emsp;&emsp;") * 12 if b.get("repeat", True) else e(b["text"])
                out.append(f'<div class="bleed" style="position:absolute;left:-200px;top:{b["y"]}px;width:1480px;height:{hh}px;background:{c};transform:rotate({b.get("angle", -8)}deg);'
                           f'transform-origin:center;display:flex;align-items:center;justify-content:{"flex-start" if b.get("repeat", True) else "center"};overflow:hidden;white-space:nowrap;'
                           f'font-family:\'LM Roman Caps 10\';letter-spacing:4px;font-size:{round(hh*.38)}px;color:{cc(b.get("text_color"), "on") if b.get("text_color") else on(c)}">{txt}</div>')
            elif k == "timeline": # sessions of a series: dots on a line, date bold, detail italic
                c = cc(b.get("color")); items = ""
                for it in b["items"]:
                    items += (f'<div style="position:relative;padding-left:64px;margin-bottom:{b.get("gap", 36)}px">'
                              f'<div style="position:absolute;left:0;top:10px;width:30px;height:30px;border-radius:50%;background:{c}"></div>'
                              f'<div style="font-weight:700;font-size:{b.get("size", 52)}px;line-height:1.05;letter-spacing:-1px">{e(it["date"])}</div>'
                              f'<div style="font-style:italic;font-size:{round(b.get("size", 52)*.62)}px;line-height:1.3;color:{cc(b.get("detail_color"), "soft")}">{e(it.get("text"))}</div></div>')
                out.append(f'<div class="gapchk" style="position:absolute;left:{b["x"]}px;top:{b["y"]}px;width:{b["w"]}px;color:{cc(b.get("text_color"), "ink")}">'
                           f'<div style="position:absolute;left:13px;top:24px;bottom:{b.get("gap", 36)+30}px;width:4px;background:{c}"></div>{items}</div>')
            elif k == "ringtext":  # text running around a circle (kicker caps)
                cx, cy, r = b["cx"], b["cy"], b["r"]; c = cc(b.get("color"), "ink"); sz = b.get("size", 40)
                pid = f"ring{cx}{cy}{r}"
                out.append(f'<svg width="1080" height="{PH}" style="position:absolute;left:0;top:0;overflow:visible"><defs><path id="{pid}" '
                           f'd="M {cx-r} {cy} a {r} {r} 0 1 1 {2*r} 0 a {r} {r} 0 1 1 {-2*r} 0"/></defs>'
                           f'<text font-family="LM Roman Caps 10" font-size="{sz}" letter-spacing="{b.get("spacing", 6)}" fill="{c}" '
                           f'transform="rotate({b.get("start", 0)} {cx} {cy})"><textPath href="#{pid}" {(chr(116)+"extLength="+chr(34)+str(b["length"])+chr(34)) if b.get("length") else ""}>{e(b["text"])}</textPath></text></svg>')
            elif k == "facts":    # detail slide: label/value rows with a coloured bar on the left
                c = cc(b.get("color")); rows = ""
                for lab, val in b["rows"]:
                    rows += (f'<div style="border-left:8px solid {c};padding-left:28px">'
                             f'<div style="font-family:\'LM Roman Caps 10\';letter-spacing:3px;font-size:{b.get("label_size", 32)}px;color:{cc(b.get("label_color"), "soft") if b.get("label_color") else SOFT};line-height:1.2">{e(lab)}</div>'
                             f'<div style="font-size:{b.get("size", 44)}px;line-height:1.22;margin-top:4px">{e(val)}</div></div>')
                out.append(f'<div class="gapchk" style="position:absolute;left:{b["x"]}px;top:{b["y"]}px;width:{b["w"]}px;display:{"grid;grid-template-columns:1fr 1fr" if b.get("columns", 1) == 2 else "flex;flex-direction:column"};gap:{b.get("gap", 34)}px;color:{cc(b.get("text_color"), "ink")}">{rows}</div>')
            elif k == "frame":    # coloured frame around the whole page
                t = b.get("t", 28)
                out.append(f'<div style="position:absolute;inset:0;border:{t}px solid {cc(b.get("color"))};pointer-events:none"></div>')
            elif k == "text":
                out.append(text(b))
            elif k == "stack":
                items = "".join(text(t, absolute=False) for t in b["items"])
                out.append(f'<div class="stk" style="position:absolute;left:{b["x"]}px;top:{b["y"]}px;width:{b["w"]}px;display:flex;flex-direction:column;'
                           f'gap:{b.get("gap", 24)}px;align-items:stretch">{items}</div>')
            elif k == "picto":
                pp = dict(p, picto=b["items"]) if b.get("items") else p   # "items": a small extra pictogram, e.g. ["fir_tree"] in a calendar
                out.append(picto(pp, f'left:{b["x"]}px;top:{b["y"]}px', b["w"], b["h"], b.get("on_color", False)))
            elif k == "logo":
                m = mark(f'left:{b["x"]}px;top:{b["y"]}px', b.get("size", 110))
                if b.get("light"):  # light version of the stamp for dark pages
                    m = m.replace('style="', 'style="filter:invert(1) sepia(.25) brightness(.97);', 1)
                out.append(m)
            else:
                raise ValueError(f"unknown block {k}")
        return '<div class="p">' + "".join(out) + "</div>"

    return compose


# Extra check for free compositions: text blocks keep a calm distance from each other and from the page edge.
GAP_JS = """() => {
  const bad = [], P = document.querySelector('.p').getBoundingClientRect(), M = 48, G = 18;
  const rect = el => { const r = document.createRange(); r.selectNodeContents(el);
    if (!el.classList.contains('glyph')) return r.getBoundingClientRect();
    // very large type: measure the letters themselves (about 0.84 em around each line's middle), not the font's tall line box
    const fs = parseFloat(getComputedStyle(el).fontSize); let u = null;
    for (const q of r.getClientRects()) { const m = (q.top + q.bottom) / 2;
      const b = {left: q.left, right: q.right, top: m - fs * .42, bottom: m + fs * .42};
      u = u ? {left: Math.min(u.left, b.left), right: Math.max(u.right, b.right), top: Math.min(u.top, b.top), bottom: Math.max(u.bottom, b.bottom)} : b; }
    return u || r.getBoundingClientRect(); };
  const T = [...document.querySelectorAll('.gapchk')].filter(x => x.textContent.trim())
    .map(el => ({b: rect(el), t: el.textContent.trim().slice(0, 24), bleed: el.classList.contains('bleed'), stack: el.closest('.stk')}));
  const hit = (a, b, g) => Math.max(a.left - b.right, b.left - a.right) < g && Math.max(a.top - b.bottom, b.top - a.bottom) < g;
  for (const x of T) if (!x.bleed && (x.b.left < P.left + M || x.b.right > P.right - M || x.b.top < P.top + M || x.b.bottom > P.bottom - M))
    bad.push('too close to the edge: ' + x.t);
  for (let i = 0; i < T.length; i++) for (let j = i + 1; j < T.length; j++) {
    const a = T[i], b = T[j];
    if (a.bleed || b.bleed) continue;
    if (a.stack && a.stack === b.stack) continue;            // a stack sets its own spacing
    if (hit(a.b, b.b, G)) bad.push('too close: ' + a.t + ' / ' + b.t);
  }
  // lines, the logo and dots must not touch text
  for (const el of document.querySelectorAll('.lineck, .mark')) {
    const r = el.getBoundingClientRect();
    for (const x of T) if (!x.bleed && hit(r, x.b, 20)) bad.push('touches text: ' + (el.classList.contains('mark') ? 'logo' : 'line') + ' / ' + x.t);
  }
  const logo = document.querySelector('.mark');
  if (logo) for (const pic of document.querySelectorAll('.picto svg > *')) {
    if (hit(logo.getBoundingClientRect(), pic.getBoundingClientRect(), 16)) { bad.push('logo touches pictogram'); break; }
  }
  if (document.querySelectorAll('.mark').length !== 1) bad.push('logo must appear exactly once');
  // readable on a phone (Paul, 20.12.): no text smaller than 28 px on the 1080 px canvas
  for (const el of document.querySelectorAll('body *')) {
    if (el.closest('svg')) continue;
    const own = [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
    if (own && parseFloat(getComputedStyle(el).fontSize) < 28) { bad.push('text too small (' + Math.round(parseFloat(getComputedStyle(el).fontSize)) + ' px): ' + el.textContent.trim().slice(0, 30)); }
  }
  return bad;
}"""
