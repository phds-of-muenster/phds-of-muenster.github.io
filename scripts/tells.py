#!/usr/bin/env python3
"""Check captions and image texts for typical "AI tells" (Paul, 20.12.: posts must read and look
like a person made them).

Usage:  python3 scripts/tells.py drafts/<folder> [--title "<official event title>"] [--render <reel script .json>]

Reads post.json (caption) and render.json (all texts on the images, every slide). Prints
"tells: none" and exits 0, or lists every finding and exits 1. A question is fine only when it
is the event's own title (pass it with --title).

Based on Wikipedia's "Signs of AI writing" (WikiProject AI Cleanup), the usual lists of LLM
habits (em dashes, "not just X but Y", lists of three, rhetorical openers, hype words, tidy
closing lines) and Paul's feedback on the library post (20.12.: a question as the headline and
an explanatory legend like "Lights on: at least one is open" look machine-made).
"""
import json, re, sys
from pathlib import Path

# phrases that read like a chatbot or an ad, in English and German (lower case, regex)
PHRASES = [
    r"\bnot (just|only|merely)\b", r"\bit'?s not (about )?\w+[,;] it'?s\b", r"\bisn'?t just\b", r"\bmore than just\b",
    r"\bnicht nur\b.*\bsondern\b", r"\bmehr als nur\b", r"\bes geht nicht (nur )?um\b",
    r"\bunlock\b", r"\belevate\b", r"\bdive (in|into)\b", r"\bdelve\b", r"\bjourney\b", r"\bgame[- ]changer\b",
    r"\bseamless(ly)?\b", r"\bempower", r"\blevel up\b", r"\bsupercharge", r"\bnavigat(e|ing) the\b", r"\btapestry\b",
    r"\bembark\b", r"\btestament\b", r"\bin today'?s\b", r"\bwhether you'?re\b", r"\bready to\b", r"\bhere'?s (what|why|how)\b",
    r"\bdon'?t miss\b", r"\bwon'?t want to miss\b", r"\bthe best part\b", r"\bkey takeaways?\b", r"\bpro tip\b",
    r"\bat least one\b", r"\blights on\b", r"\bsave for later\b", r"\bsave the date\b", r"\bswipe\b", r"\bdetails\s*→", r"\bstay tuned\b",
    r"\btauch(e|t)? ein\b", r"\bentdecke\b", r"\bspannende einblicke\b", r"\bwertvolle tipps\b", r"\bverpass(e|t)? (es )?nicht\b",
    r"\bnicht verpassen\b", r"\bbereit für\b", r"\begal ob\b", r"\bnächste level\b", r"\bmaßgeschneidert", r"\bganzheitlich",
    r"\bmehrwert\b", r"\bin der heutigen\b", r"\bdas beste daran\b", r"\bfazit\b", r"\bkurz gesagt\b",
]
# Paul's own series label for offer reels (5.12.) is allowed
ALLOWED_QUESTIONS = {"wusstest du", "did you know", "wusstest du did you know"}
EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF]")


def texts_from_render(r):
    out = []
    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k == "text" and isinstance(v, str):
                    out.append(v)
                elif k == "rows" and isinstance(v, list):
                    for row in v:
                        if isinstance(row, list):
                            out.extend(x for x in row if isinstance(x, str))
                elif k == "lines" and isinstance(v, list):
                    out.extend(l.get("text", "") for l in v if isinstance(l, dict))
                else:
                    walk(v)
        elif isinstance(o, list):
            for x in o:
                walk(x)
    walk(r)
    return out


def check_text(t, where, title, probs):
    low = t.lower()
    for p in PHRASES:
        if re.search(p, low):
            probs.append(f'{where}: "{re.search(p, low).group(0)}" in "{t.strip()[:60]}"')
    if "—" in t:
        probs.append(f'{where}: em dash in "{t.strip()[:60]}" (use a comma, colon or full stop)')
    if EMOJI.search(t):
        probs.append(f"{where}: emoji")
    if t.count("!") > 1:
        probs.append(f'{where}: several exclamation marks in "{t.strip()[:60]}"')


def main(folder, title=None, render=None):
    d = Path(folder)
    probs = []
    norm = lambda s: re.sub(r"\W+", " ", (s or "").lower()).strip()
    try:
        cap = json.loads((d / "post.json").read_text()).get("caption", "")
    except Exception:
        cap = ""
    if cap:
        body = cap.split("\n#")[0]
        check_text(body, "caption", title, probs)
        first = next((l for l in cap.splitlines() if l.strip()), "")
        if first.strip().endswith("?") and norm(first) != norm(title):
            probs.append(f'caption: opens with a question ("{first.strip()[:60]}"); start with the plain title or fact')
        # lists of three adjectives or nouns ("clear, calm and focused") more than once
        triples = re.findall(r"\b\w+, \w+,? (?:and|und) \w+\b", body)
        if len(triples) > 1:
            probs.append(f"caption: {len(triples)} lists of three ({'; '.join(triples[:3])}); vary the rhythm")
    try:
        r = json.loads((Path(render) if render else d / "render.json").read_text())
    except Exception:
        r = None
    if r is not None:
        img = texts_from_render(r)
        for t in img:
            check_text(t, "image", title, probs)
            if t.strip().endswith("?") and norm(t) not in ALLOWED_QUESTIONS and norm(t) != norm(title) and not norm(title).startswith(norm(t)):
                probs.append(f'image: question as text ("{t.strip()[:60]}"); state the fact instead')
        legend = [t for t in img if re.match(r"^\s*[\w ]{2,20}:\s", t) and re.search(r"\b(means?|=|is open|are open|bedeutet)\b", t.lower())]
        for t in legend:
            probs.append(f'image: explanatory legend ("{t.strip()[:60]}"); show the information directly')
    if probs:
        print("tells:\n  " + "\n  ".join(dict.fromkeys(probs)))
        return 1
    print("tells: none")
    return 0


if __name__ == "__main__":
    args = sys.argv[1:]
    title = render = None
    if "--title" in args:
        i = args.index("--title"); title = args[i + 1]; del args[i:i + 2]
    if "--render" in args:
        i = args.index("--render"); render = args[i + 1]; del args[i:i + 2]
    sys.exit(main(args[0], title, render))
