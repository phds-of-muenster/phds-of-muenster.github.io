"""New layout concepts and variations, built from kit.py (see DESIGN.md).

A concept is used in real posts only after Paul approved it; then it joins the rotation
(DESIGN.md and the sheet's Anleitung). Until then the designer renders it only as an
alternative next to the standard draft (alt_<name>.jpg).
build_concepts(R) gets render.py's globals (CAT, picto, mark) and returns {name: layout_fn}.
"""
from kit import page, field, band, arch, arcade_row, stack, row, kicker, headline, big_date, line, spacer, SOFT


def build_concepts(R):
    CAT, picto, mark = R["CAT"], R["picto"], R["mark"]

    def s4_band_oben(p):
        """Example recombination: colour band on top with the date, headline below, scene and meta at the bottom.
        Status: concept, not approved."""
        c = CAT[p["cat"]]
        return page(
            field(c, 0, 360),
            stack(kicker(p["kicker"]), big_date(p["date_big"], 132), top=80),
            stack(headline(p["title"], 104), line(p.get("sub"), 40, color=SOFT), top=440),
            picto(p, "left:80px;bottom:150px", 400, 220),
            stack(line(p.get("time"), 34, False), line(p.get("register"), 32), bottom=150, left=520, align="right"),
            mark("right:80px;bottom:30px"),
        )

    return {"S4": s4_band_oben}
