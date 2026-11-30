"""Layout kit: building blocks for new post layouts and variations (see DESIGN.md).

Page 1080 x 1350 px. Two kinds of blocks:
- shapes, placed absolutely: field, band, arch, arcade_row
- content, stacked: kicker, headline, big_date, line, spacer, row, picto (from render.py)
Put content into stack(...) boxes; a stack flows top-down (or bottom-up with at="bottom"),
so a longer headline pushes the lines below it instead of overlapping them.

A layout is a function p -> page(...). Register new ones in scripts/concepts.py (CONCEPTS);
render.py picks them up. The presets S1-S3, W1-W2 live in render.py.

Grid: outer margin 80, text column 80..1000, spacing in steps of 8 px.
Type: headline LM Roman bold caps 96-132 px; date 116-150 px; meta 32-38 px italic; kicker caps 28 px.
"""
import html, re

CREAM, INK, SOFT = "#F3ECDD", "#1E1B18", "#625B52"
M = 80
e = lambda s: html.escape(re.sub(r"\s*·\s*", ", ", s or ""))


def page(*blocks):
    return '<div class="p">' + "".join(b for b in blocks if b) + "</div>"

# ---- shapes (absolute) ----
def field(color, top=0, height=760):
    return f'<div style="position:absolute;left:0;right:0;top:{top}px;height:{height}px;background:{color}"></div>'

def band(color, height=230, at="bottom"):
    return f'<div style="position:absolute;left:0;right:0;{at}:0;height:{height}px;background:{color}"></div>'

def arch(color, left=150, right=150, top=450, bottom=0):
    w = 1080 - left - right
    return (f'<div style="position:absolute;left:{left}px;right:{right}px;top:{top}px;bottom:{bottom}px;'
            f'background:{color};border-radius:{w/2}px {w/2}px 0 0"></div>')

def arcade_row(color, y, n=9, stroke=4):
    aw = 1080 / n
    d = " ".join(f"M{i*aw+10:.0f} 118 V56 A50 50 0 0 1 {(i+1)*aw-10:.0f} 56 V118" for i in range(n))
    return f'<svg width="1080" height="118" viewBox="0 0 1080 118" style="position:absolute;left:0;top:{y}px"><path d="{d}" fill="none" stroke="{color}" stroke-width="{stroke}"/></svg>'

# ---- stacking container ----
def stack(*children, top=None, bottom=None, left=M, right=M, gap=24, align="left"):
    """Vertical flow box. Give top= (flows down) or bottom= (grows upward)."""
    pos = f"top:{top}px" if top is not None else f"bottom:{bottom}px"
    items = {"left": "flex-start", "center": "center", "right": "flex-end"}[align]
    return (f'<div style="position:absolute;left:{left}px;right:{right}px;{pos};display:flex;flex-direction:column;'
            f'gap:{gap}px;align-items:{items};text-align:{align}">' + "".join(c for c in children if c) + "</div>")

def row(*children, gap=30, align="flex-end"):
    """Horizontal group inside a stack, e.g. big date left, times right."""
    return (f'<div style="display:flex;justify-content:space-between;align-items:{align};gap:{gap}px;align-self:stretch">'
            + "".join(c for c in children if c) + "</div>")

# ---- content ----
def kicker(text):
    return f'<div class="caps">{e(text)}</div>' if text else ""

def headline(text, size=112):
    return (f'<div class="head fit" style="font-size:{size}px;line-height:.95;letter-spacing:-1px;align-self:stretch">'
            f'{e(text)}</div>') if text else ""

def big_date(text, size=128):
    return f'<div class="b" style="font-size:{size}px;line-height:.95;letter-spacing:-3px;white-space:nowrap">{e(text)}</div>' if text else ""

def line(text, size=34, italic=True, color=INK):
    return (f'<div class="{"i" if italic else ""}" style="font-size:{size}px;line-height:1.35;color:{color}">'
            f'{e(text)}</div>') if text else ""

def spacer(h):
    return f'<div style="height:{h}px;flex:none"></div>'
