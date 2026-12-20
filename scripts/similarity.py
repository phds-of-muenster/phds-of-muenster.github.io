#!/usr/bin/env python3
"""Similarity check for a new draft (Paul, 20.12.: no post may look like a copy of another).

Usage:  python3 scripts/similarity.py drafts/<POSTDATE>_<ID>

Compares the draft's cover (slide_01.jpg, else post.jpg) with the covers of the 9 drafts
nearest in posting date (reels and the draft itself excluded), and its details slide
(slide_02.jpg, if any) with their details slides. The comparison is colour blind: it
correlates blurred edge maps, so the same layout in another colour still counts as the same.
It also flags the same post colour as the post right before it (render.json "color").

Prints "similar: none" and exits 0, or lists the problems and exits 1. Calibration
(20.12.): the old drafts Paul found "too similar" score 0.60 to 0.77 against each other,
the free compositions of preview v4 at most 0.40.
"""
import json, re, sys
from datetime import date
from pathlib import Path

import cv2
import numpy as np

COVER_MAX = 0.55     # cover vs. any of the 9 neighbours
DETAILS_MAX = 0.80   # details slide vs. neighbours' details slides (same structure on purpose, so a looser limit)
NEIGHBOURS = 9


def edge_sig(path, w=54, h=68):
    im = cv2.imread(str(path))
    im = cv2.resize(im, (270, 338), interpolation=cv2.INTER_AREA)
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
    m = cv2.magnitude(cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3))
    m = cv2.resize(cv2.GaussianBlur(m, (0, 0), 4), (w, h), interpolation=cv2.INTER_AREA)
    m -= m.mean()
    return m / (np.linalg.norm(m) + 1e-6)


def folder_date(d):
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})_", d.name)
    return date(*map(int, m.groups())) if m else None


def images(d):
    cover = d / "slide_01.jpg" if (d / "slide_01.jpg").exists() else d / "post.jpg"
    details = d / "slide_02.jpg" if (d / "slide_02.jpg").exists() else None
    return (cover if cover.exists() else None), details


def colour(d):
    try:
        r = json.loads((d / "render.json").read_text())
        r = r[0] if isinstance(r, list) else r
        return (r.get("color") or "").lower() or None
    except Exception:
        return None


def main(folder):
    me = Path(folder).resolve()
    my_date = folder_date(me)
    cov, det = images(me)
    if not cov or not my_date:
        print("similar: cannot check (no post.jpg/slide_01.jpg or no date in folder name)")
        return 1
    others = [d for d in me.parent.iterdir()
              if d.is_dir() and d != me and "REEL" not in d.name and folder_date(d) and images(d)[0]]
    others.sort(key=lambda d: (abs((folder_date(d) - my_date).days), d.name))
    near = others[:NEIGHBOURS]
    sc, sd = edge_sig(cov), (edge_sig(det) if det else None)
    probs = []
    for d in near:
        oc, od = images(d)
        s = float((sc * edge_sig(oc)).sum())
        if s >= COVER_MAX:
            probs.append(f"cover too similar to {d.name} ({s:.2f}, limit {COVER_MAX})")
        if sd is not None and od is not None:
            s2 = float((sd * edge_sig(od)).sum())
            if s2 >= DETAILS_MAX:
                probs.append(f"details slide too similar to {d.name} ({s2:.2f}, limit {DETAILS_MAX})")
    before = [d for d in others if folder_date(d) <= my_date]
    if before:
        prev = max(before, key=lambda d: (folder_date(d), d.name))
        if colour(me) and colour(me) == colour(prev):
            probs.append(f"same colour {colour(me)} as the post before ({prev.name})")
    if probs:
        print("similar:\n  " + "\n  ".join(probs))
        return 1
    print(f"similar: none (checked against {len(near)} drafts)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
