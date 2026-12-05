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
  {"b": "picto", "x","y","w","h", "on_color": false}                     the post's pictogram (from "picto")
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
            cls = "gapchk" + (" fit" if t.get("role") in ("head", "date") else "") + (" bleed" if t.get("bleed") else "")
            return (f'<div class="{cls}" style="{pos}font-size:{size}px;{css};text-align:{t.get("align", "left")};'
                    f'color:{cc(t.get("color"), "ink")}">{e(t.get("text"))}</div>')

        out = []
        for b in p["blocks"]:
            k = b["b"]
            if k == "field":
                out.append(f'<div style="position:absolute;left:{b["x"]}px;top:{b["y"]}px;width:{b["w"]}px;height:{b["h"]}px;'
                           f'background:{cc(b.get("color"))};border-radius:{b.get("r", 0)}px"></div>')
            elif k == "arch":
                r = b["w"] / 2
                rad = f"{r}px {r}px 0 0" if b.get("dir", "up") == "up" else f"0 0 {r}px {r}px"
                out.append(f'<div style="position:absolute;left:{b["x"]}px;top:{b["y"]}px;width:{b["w"]}px;height:{b["h"]}px;'
                           f'background:{cc(b.get("color"))};border-radius:{rad}"></div>')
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
            elif k == "text":
                out.append(text(b))
            elif k == "stack":
                items = "".join(text(t, absolute=False) for t in b["items"])
                out.append(f'<div class="stk" style="position:absolute;left:{b["x"]}px;top:{b["y"]}px;width:{b["w"]}px;display:flex;flex-direction:column;'
                           f'gap:{b.get("gap", 24)}px;align-items:stretch">{items}</div>')
            elif k == "picto":
                out.append(picto(p, f'left:{b["x"]}px;top:{b["y"]}px', b["w"], b["h"], b.get("on_color", False)))
            elif k == "logo":
                out.append(mark(f'left:{b["x"]}px;top:{b["y"]}px', b.get("size", 110)))
            else:
                raise ValueError(f"unknown block {k}")
        return '<div class="p">' + "".join(out) + "</div>"

    return compose


# Extra check for free compositions: text blocks keep a calm distance from each other and from the page edge.
GAP_JS = """() => {
  const bad = [], P = document.querySelector('.p').getBoundingClientRect(), M = 48, G = 18;
  const rect = el => { const r = document.createRange(); r.selectNodeContents(el); return r.getBoundingClientRect(); };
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
  return bad;
}"""
