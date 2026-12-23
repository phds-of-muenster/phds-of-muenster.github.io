"""Pictogram kit: build event-specific scenes from a few primitives.

STYLE (binding, see DESIGN.md): single-weight line drawing in ink #1E1B18, round caps and joins,
stroke 5 in a unit box 200 high (ground line at y=190), flat accent fills only, no faces,
no text, no shading, no clip-art detail. At most 3 to 4 elements per scene.

A scene is a list of items placed left to right on one ground line. Each item is either a
name ("tree_winter") or a dict with options, e.g.
    {"name": "figure", "pose": "walk", "hold": "suitcase"}
    {"name": "figure", "pose": "talk", "flip": True, "bubble": True}
Figures: poses walk, stand, talk, read, wave; hold: suitcase, book, cup, laptop; hat: "grad".
Every item also takes "flip" (mirror) and "scale" (e.g. 0.8).
Props, nature and Münster motifs: see ITEMS below. New primitives may be added here in the same style.

    scene(items, accent, width, height)  -> <svg>
"""
INK = "#1E1B18"
SW = 5
_LINE = [INK]  # line colour of the current scene (cream on dark colour fields)


def _g(body, x=0, flip=False, s=1.0, w=200):
    tr = f"translate({x + (w * s if flip else 0)},{190 * (1 - s)}) scale({-s if flip else s},{s})"
    return (f'<g transform="{tr}" fill="none" stroke="{_LINE[0]}" stroke-width="{SW / s:.2f}" '
            f'stroke-linecap="round" stroke-linejoin="round">{body}</g>')


# ---------------------------------------------------------------- figures (unit width 90)
def figure(accent, pose="walk", hold=None, bubble=False, hat=None):
    cx, top, r = 45, 40, 13
    neck, hip, sh = top + 2 * r + 4, 128, top + 2 * r + 14
    legs = {"walk": f"M{cx+2} {hip} L{cx+24} 190 M{cx+2} {hip} L{cx-18} 190",
            "stand": f"M{cx} {hip} L{cx+10} 190 M{cx} {hip} L{cx-10} 190",
            "talk": f"M{cx} {hip} L{cx+12} 190 M{cx} {hip} L{cx-10} 190",
            "read": f"M{cx} {hip} L{cx+10} 190 M{cx} {hip} L{cx-10} 190",
            "wave": f"M{cx} {hip} L{cx+12} 190 M{cx} {hip} L{cx-10} 190"}[pose]
    arms = {"walk": f"M{cx+1} {sh} L{cx-20} {hip-6} M{cx+1} {sh} L{cx+22} {hip-14}",
            "stand": f"M{cx} {sh} L{cx-14} {hip} M{cx} {sh} L{cx+14} {hip}",
            "talk": f"M{cx} {sh} L{cx-14} {hip} M{cx} {sh} L{cx+20} {sh+18} L{cx+30} {sh-2}",
            "read": f"M{cx} {sh} L{cx+16} {sh+28} L{cx+30} {sh+20} M{cx} {sh} L{cx+10} {sh+34} L{cx+30} {sh+24}",
            "wave": f"M{cx} {sh} L{cx-14} {hip} M{cx} {sh} L{cx+22} {sh-14} L{cx+26} {sh-38}"}[pose]
    body = f'<circle cx="{cx}" cy="{top + r}" r="{r}"/><path d="M{cx} {neck} L{cx + 2} {hip}"/><path d="{legs}"/><path d="{arms}"/>'
    if hat == "grad":
        body += f'<path d="M{cx-20} {top+2} L{cx} {top-8} L{cx+20} {top+2} L{cx} {top+12} Z" fill="{_LINE[0]}"/><path d="M{cx+20} {top+2} v14"/>'
    hx, hy = {"walk": (cx + 22, hip - 14), "stand": (cx + 14, hip), "talk": (cx - 14, hip),
              "read": (cx + 30, sh + 22), "wave": (cx - 14, hip)}[pose]
    if hold == "suitcase":
        body += f'<rect x="{hx-12}" y="{hy+4}" width="30" height="24" rx="4" fill="{accent}"/><path d="M{hx-2} {hy+4} v-4 h10 v4"/>'
    elif hold == "book" or pose == "read":
        body += f'<path d="M{hx-16} {hy-14} l14 6 l14 -6 v20 l-14 6 l-14 -6 z" fill="{accent}"/>'
    elif hold == "cup":
        body += f'<path d="M{hx-6} {hy} h14 v12 a7 7 0 0 1 -14 0 z" fill="{accent}"/>'
    elif hold == "laptop":
        body += f'<rect x="{hx-10}" y="{hy-16}" width="26" height="18" rx="2" fill="{accent}"/>'
    if bubble:
        body += (f'<path d="M{cx+8} {top-26} h34 a8 8 0 0 1 8 8 v12 a8 8 0 0 1 -8 8 h-20 l-10 8 v-8 h-4 '
                 f'a8 8 0 0 1 -8 -8 v-12 a8 8 0 0 1 8 -8 z" fill="{accent}"/>')
    return body


# ---------------------------------------------------------------- nature (unit width 200)
def _trunk():
    return ('<path d="M100 190 V70 M100 150 L62 108 M100 126 L140 86 M100 100 L78 60 M100 100 L122 52 '
            'M62 108 l-4 -16 M140 86 l6 -14 M78 60 l-10 -8 M122 52 l10 -8"/>')

def _dots(pts, r, fill):
    return "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="none"/>' for x, y in pts)

def tree_winter(a):  return _trunk() + _dots([(40, 60), (160, 40), (150, 130), (45, 150), (170, 95), (30, 105), (100, 25), (130, 165), (70, 30)], 2.5, _LINE[0])
def tree_spring(a):  return _trunk() + _dots([(62, 104), (140, 82), (78, 58), (122, 50), (58, 90), (146, 70), (100, 70), (88, 44), (132, 100)], 7, a)
def tree_summer(a):  return f'<path d="M100 190 V110"/><circle cx="100" cy="76" r="56" fill="{a}"/>'
def tree_autumn(a):
    return _trunk() + "".join(f'<path d="M{x} {y} q6 -8 12 0 q-6 8 -12 0z" fill="{a}" stroke="none"/>'
                              for x, y in [(56, 100), (134, 80), (74, 54), (118, 46), (150, 130), (50, 155), (160, 172), (84, 176)])
def sun(a):          return f'<circle cx="100" cy="90" r="30" fill="{a}"/>' + "".join(f'<path d="M100 46 v-14" transform="rotate({d} 100 90)"/>' for d in range(0, 360, 45))
def cloud(a):        return f'<path d="M50 140 h100 a26 26 0 0 0 0 -52 a36 36 0 0 0 -68 -6 a28 28 0 0 0 -32 58 z" fill="{a}"/>'
def snowflake(a):    return "".join(f'<g transform="rotate({d} 100 100)"><path d="M100 60 V140 M100 72 l-10 -10 M100 72 l10 -10 M100 128 l-10 10 M100 128 l10 10"/></g>' for d in (0, 60, 120))
def leaf(a):         return f'<path d="M50 160 C50 90 100 50 160 45 C158 110 120 160 50 160 Z" fill="{a}"/><path d="M50 160 L130 80"/>'

# ---------------------------------------------------------------- objects (unit width 200)
def book_pen(a):     return f'<path d="M40 150 L100 165 L160 150 V70 L100 85 L40 70 Z" fill="{a}"/><path d="M100 85 V165"/><path d="M150 40 L120 100 l-4 14 l11 -9 L157 44 Z"/>'
def book_open(a):    return f'<path d="M100 72 C80 58 52 56 26 62 V158 C52 152 80 154 100 168 Z" fill="{a}"/><path d="M100 72 C120 58 148 56 174 62 V158 C148 152 120 154 100 168 Z" fill="{a}"/>'
def speech(a):       return f'<path d="M30 60 h90 a14 14 0 0 1 14 14 v40 a14 14 0 0 1 -14 14 h-56 l-20 18 v-18 h-14 a14 14 0 0 1 -14 -14 v-40 a14 14 0 0 1 14 -14z" fill="{a}"/><path d="M150 96 h20 a10 10 0 0 1 10 10 v30 a10 10 0 0 1 -10 10 h-6 v14 l-16 -14 h-34 a10 10 0 0 1 -10 -10 v-6"/>'
def briefcase(a):    return f'<rect x="40" y="80" width="120" height="85" rx="10" fill="{a}"/><path d="M78 80 V64 a8 8 0 0 1 8 -8 h28 a8 8 0 0 1 8 8 v16 M40 118 h120"/>'
def laptop(a):       return f'<rect x="52" y="62" width="96" height="66" rx="6" fill="{a}"/><path d="M34 150 h132 l-12 -20 h-108 z"/>'
def cup(a):          return f'<path d="M60 110 h70 v40 a35 35 0 0 1 -70 0 z" fill="{a}"/><path d="M130 120 h10 a14 14 0 0 1 0 28 h-12 M80 90 q-8 -10 0 -20 M100 90 q-8 -10 0 -20"/>'
def globe(a):        return f'<circle cx="100" cy="110" r="58" fill="{a}"/><path d="M42 110 h116 M100 52 c-30 30 -30 86 0 116 c30 -30 30 -86 0 -116"/>'
def plane(a):        return f'<path d="M30 120 L170 70 L150 100 L100 110 L80 150 L70 150 L76 112 L40 124 Z" fill="{a}"/>'
def mortarboard(a):  return f'<path d="M20 90 L100 55 L180 90 L100 125 Z" fill="{a}"/><path d="M60 108 v34 c20 14 60 14 80 0 v-34 M180 90 v40"/>'
def heart(a):        return f'<path d="M100 165 C40 120 40 70 75 62 C90 58 100 70 100 80 C100 70 110 58 125 62 C160 70 160 120 100 165 Z" fill="{a}"/>'
def microphone(a):   return f'<rect x="82" y="40" width="36" height="70" rx="18" fill="{a}"/><path d="M66 96 a34 34 0 0 0 68 0 M100 130 V170 M80 170 h40"/>'
def calendar(a):     return f'<rect x="40" y="60" width="120" height="110" rx="8" fill="{a}"/><path d="M40 92 h120 M72 48 v22 M128 48 v22"/>'

# ---------------------------------------------------------------- Münster motifs (unit width 200)
def arcade(a):       return "".join(f'<path d="M{x} 190 V120 A27 27 0 0 1 {x+54} 120 V190"/>' for x in (19, 73, 127)) + '<path d="M10 100 H190"/>'
def gable(a):        return f'<path d="M50 190 V100 L70 100 L70 80 L85 80 L85 60 L100 40 L115 60 L115 80 L130 80 L130 100 L150 100 V190 Z" fill="{a}"/><path d="M80 190 v-40 a20 20 0 0 1 40 0 v40"/>'
def signpost(a):     return f'<path d="M100 190 V40"/><path d="M100 58 H160 L178 74 L160 90 H100 Z" fill="{a}"/><path d="M100 104 H42 L24 120 L42 136 H100"/>'
def bike(a):         return '<circle cx="55" cy="150" r="32"/><circle cx="145" cy="150" r="32"/><path d="M55 150 L85 100 L130 100 L145 150 M85 100 L105 150 L130 100 M80 88 h18 M130 100 l-6 -20 h14"/>'

def quiz(a):         return f'<path d="M36 40 h128 a16 16 0 0 1 16 16 v76 a16 16 0 0 1 -16 16 h-74 l-28 26 v-26 h-26 a16 16 0 0 1 -16 -16 v-76 a16 16 0 0 1 16 -16 z" fill="{a}"/><path d="M80 78 a20 20 0 1 1 28 18 c-6 3 -8 7 -8 13 v4"/><circle cx="100" cy="130" r="4" fill="{_LINE[0]}"/>'
def pen_spark(a):    return f'<path d="M160 50 L80 140 l-6 20 l18 -10 L172 60 Z" fill="{a}"/><path d="M150 61 l12 10 M40 176 h72"/><path d="M62 36 Q66 64 92 68 Q66 72 62 100 Q58 72 32 68 Q58 64 62 36 Z" fill="{a}"/><path d="M150 124 q2 12 14 14 q-12 2 -14 14 q-2 -12 -14 -14 q12 -2 14 -14 z"/>'

def nib(a):          return (f'<g transform="translate(66 174) rotate(40) scale(1.3) translate(-100 -170)" stroke-width="{SW / 1.3:.2f}">'
                             f'<path d="M100 170 L72 108 Q72 84 86 66 H114 Q128 84 128 108 Z" fill="{a}"/>'
                             '<path d="M86 66 V44 H114 V66 M100 170 V118"/><circle cx="100" cy="110" r="6"/></g><path d="M8 176 H58"/>')

def laptop_spark(a): return (f'<rect x="52" y="62" width="96" height="66" rx="6" fill="{a}"/><path d="M34 150 h132 l-12 -20 h-108 z"/>'
                             '<path d="M100 72 Q103 92 122 95 Q103 98 100 118 Q97 98 78 95 Q97 92 100 72 Z"/>'
                             '<path d="M166 22 q2 12 14 14 q-12 2 -14 14 q-2 -12 -14 -14 q12 -2 14 -14 z"/>')

def manuscript(a):   return (f'<path d="M46 28 H122 L154 60 V176 H46 Z" fill="{a}"/><path d="M122 28 V60 H154"/>'
                             '<path d="M68 84 H132 M68 108 H132 M68 132 H104 M68 156 H96"/>'
                             '<path d="M186 96 L130 168 l-4 16 l14 -8 L194 104 Z"/><path d="M178 106 l9 8"/>')

def sailboat(a):     return (f'<path d="M50 138 H160 L142 160 H68 Z" fill="{a}"/><path d="M104 138 V28"/>'
                             f'<path d="M109 34 Q152 78 154 126 H109 Z" fill="{a}"/><path d="M99 46 L62 126 H99 Z"/>'
                             '<path d="M22 176 q16 -10 32 0 t32 0 t32 0 t32 0 t32 0"/><path d="M12 62 H44 M20 88 H46"/>')

def books(a):        return (f'<path d="M34 176 V60 H66 V176 Z" fill="{a}"/><path d="M66 176 V40 H102 V176 Z"/>'
                             f'<path d="M108 72 L138 62 L174 163 L144 173 Z" fill="{a}"/>'
                             '<path d="M34 84 H66 M66 66 H102 M66 150 H102 M117 96 L147 86 M14 176 H186"/>')

def warning(a):      return (f'<path d="M100 26 L178 168 H22 Z" fill="{a}" stroke-linejoin="round"/>'
                             f'<path d="M100 76 V122"/><circle cx="100" cy="146" r="7" fill="{_LINE[0]}" stroke="none"/>')
def fir_tree(a):     return (f'<path d="M100 24 L146 92 H124 L166 156 H34 L76 92 H54 Z" fill="{a}"/><path d="M100 156 V186"/>')
def fireworks(a):    # a New Year's rocket on its stick, flying up to the right, with sparks
    return ('<g transform="rotate(24 100 105)">'
            f'<path d="M76 70 L100 24 L124 70 Z" fill="{a}"/><rect x="76" y="70" width="48" height="62" fill="{a}"/>'
            '<path d="M76 104 H124 M100 132 V184 M84 142 l-20 16 M116 142 l20 16"/></g>')

ITEMS = {"figure": (figure, 90)}
for _f in [tree_winter, tree_spring, tree_summer, tree_autumn, sun, cloud, snowflake, leaf, book_pen, book_open, speech, briefcase,
           laptop, cup, globe, plane, mortarboard, heart, microphone, calendar, arcade, gable, signpost, bike, quiz, pen_spark, nib, laptop_spark, manuscript, sailboat, books, fir_tree, fireworks, warning]:
    ITEMS[_f.__name__] = (_f, 200)

SEASON = {12: "winter", 1: "winter", 2: "winter", 3: "spring", 4: "spring", 5: "spring",
          6: "summer", 7: "summer", 8: "summer", 9: "autumn", 10: "autumn", 11: "autumn"}


GROUNDED = {"figure", "tree_winter", "tree_spring", "tree_summer", "tree_autumn", "arcade", "gable", "signpost", "bike"}


def scene(items, accent, width=360, height=240, ground=None, gap=10, ink=INK):
    """ground=None: draw the ground line only if something stands on it (figures, trees, buildings)."""
    _LINE[0] = ink
    names = [it if isinstance(it, str) else it["name"] for it in items]
    if ground is None:
        ground = any(n in GROUNDED for n in names)
    x, parts = 0, []
    for it in items:
        spec = {"name": it} if isinstance(it, str) else dict(it)
        fn, w = ITEMS[spec.pop("name")]
        flip, s = spec.pop("flip", False), spec.pop("scale", 1.0)
        parts.append(_g(fn(accent, **spec), x, flip, s, w)); x += w * s + gap
    vb = x - gap
    top = -40 if ground or "figure" in names else 20   # single objects: crop the empty sky so they can be larger
    line = f'<path d="M6 190 H{vb - 6}" stroke="{ink}" stroke-width="{SW}" stroke-linecap="round"/>' if ground else ""
    return (f'<svg aria-hidden="true" width="{width}" height="{height}" viewBox="0 {top} {vb} {200 - top + (0 if ground else -10)}" '
            f'preserveAspectRatio="xMidYMax meet">{"".join(parts)}{line}</svg>')
