"""New layout concepts and variations, built from kit.py (see DESIGN.md).

A concept is used in real posts only after Paul approved it; then it joins the rotation
(DESIGN.md and the sheet's Anleitung). Until then the designer renders it only as an
alternative next to the standard draft (alt_<name>.jpg).
build_concepts(R) gets render.py's globals (CAT, picto, mark) and returns {name: layout_fn}.
"""
from kit import e, page, field, band, arch, arcade_row, stack, row, kicker, headline, big_date, line, spacer, SOFT


def build_concepts(R):
    CAT, picto, mark, col = R["CAT"], R["picto"], R["mark"], R["col"]

    def s4_band_oben(p):
        """Example recombination: colour band on top with the date, headline below, scene and meta at the bottom.
        Status: concept, not approved."""
        c = col(p)
        return page(
            field(c, 0, 360),
            stack(kicker(p["kicker"]), big_date(p["date_big"], 132), top=80),
            stack(headline(p["title"], 104), line(p.get("sub"), 40, color=SOFT), top=440),
            picto(p, "left:80px;bottom:150px", 400, 220),
            stack(line(p.get("time"), 34, False), line(p.get("register"), 32), bottom=150, left=520, align="right"),
            mark("right:80px;bottom:30px"),
        )

    def s5_weg(p):
        """Concept 'Weg' (path): the scene walks along the top edge of a colour field, like a path
        across the page; title on cream above, date and details in the field below.
        Suits Walk & Talk and other events where the scene tells the story. Status: concept, not approved."""
        c = col(p)
        t = R["on"](c)
        return page(
            stack(kicker(p["kicker"]), headline(p["title"], 100), line(p.get("sub"), 38, color=SOFT), top=80, gap=28),
            field(c, 840, 510),
            picto(p, "right:80px;top:560px", 480, 290),
            stack(row(f'<div class="b" style="font-size:150px;line-height:.9;letter-spacing:-3px;white-space:nowrap;color:{t}">{e(p["date_big"])}</div>',
                      f'<div style="font-size:34px;line-height:1.4;text-align:right;white-space:nowrap;color:{t}">{p["time_html"]}</div>'),
                  line(p.get("register"), 34, color=t), top=960, gap=56),
            mark("right:80px;bottom:40px"),
        )

    return {"K1": s4_band_oben, "K2": s5_weg}  # experimental concepts (renamed; S4-S9 are now approved presets)
