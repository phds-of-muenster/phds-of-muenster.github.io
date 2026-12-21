"""Weekly analytics for @phds_of_muenster (Paul, 21.12.). Offline: reads only files in the repo, never calls an API.

Usage: python3 scripts/analytics.py [--out data/analytics/<date>.json] [--report]
  --report also writes data/analytics/report.json (numbers for the hub; "findings" and "proposals" empty, the analytics role fills them)

Reads data/insights/*.json (weekly snapshots written by the "Instagram insights" workflow), published/*.json
(media id -> our draft folder) and drafts/<folder>/post.json + render.json (format of each post).
Prints a short German report (Markdown) and writes the numbers as JSON.

Formats: Reel, Foto-Karussell (own photos), Grafik-Karussell, Grafik (single image), Story-only posts are not counted,
"vor Pipeline" = posts made by hand before December 2026.
Rates: Interaktionsrate = total_interactions / reach; Reichweite je Follower = reach / followers;
Speicher- und Teilrate = saved or shares / reach. Without insights (missing permission) only likes and comments are used.
Medians, not means: with a handful of posts one outlier would decide everything. Fewer than 3 posts in a group = "zu wenig Daten".
"""
import json, sys, statistics
from collections import defaultdict
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BERLIN = timezone(timedelta(hours=1))  # good enough for weekday/hour buckets in winter; summer posts shift by 1 h
WD = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]


def load_json(p):
    try: return json.loads(Path(p).read_text())
    except Exception: return None


def our_posts():
    """media_id -> {folder, id, kind, format}"""
    out = {}
    for f in (ROOT / "published").glob("*.json"):
        if f.name in ("feed.json", "api_pause.json"): continue
        r = load_json(f) or {}
        if r.get("status") != "published" or not r.get("media_id"): continue
        folder = r.get("folder", f.stem)
        d = ROOT / "drafts" / folder
        pj = load_json(d / "post.json") or {}
        rj = load_json(d / "render.json")
        rid = (r.get("id") or "").upper()
        kind = ("Reel" if "REEL" in rid or "REEL" in folder.upper() else "Info" if rid.startswith("INFO") or "_Info" in folder
                else "Übersicht" if rid.startswith("UE") else "Rückblick" if pj.get("layout") in ("Karussell", "Foto") else "Event")
        if pj.get("type") == "reel" or kind == "Reel": fmt = "Reel"
        elif pj.get("type") == "carousel":
            post = rj[0] if isinstance(rj, list) and rj else rj if isinstance(rj, dict) else {}
            fmt = "Grafik-Karussell" if post and post.get("slides") else "Foto-Karussell"
        else: fmt = "Grafik"
        out[r["media_id"]] = {"folder": folder, "id": r.get("id"), "kind": kind, "format": fmt}
    return out


def median(xs):
    xs = [x for x in xs if isinstance(x, (int, float))]
    return round(statistics.median(xs), 3) if xs else None


def main():
    snaps = sorted((ROOT / "data" / "insights").glob("20*.json"))
    if not snaps: sys.exit("no insights snapshot yet (workflow 'Instagram insights')")
    latest = load_json(snaps[-1])
    followers = (latest.get("account") or {}).get("followers_count")
    history = []
    for s in snaps:
        j = load_json(s) or {}
        fc = (j.get("account") or {}).get("followers_count")
        if fc is not None: history.append((s.stem, fc))
    ours = our_posts()
    has_insights = any(m.get("metrics") for m in latest.get("media", []))
    rows = []
    media = latest.get("media") or []
    if not media:  # no insights at all: fall back to the feed snapshot (likes and comments)
        media = (load_json(ROOT / "published" / "feed.json") or {}).get("media", [])
    for m in media:
        info = ours.get(m["id"], {"format": "vor Pipeline", "kind": "vor Pipeline", "folder": None, "id": None})
        mt = m.get("metrics") or {}
        ts = datetime.strptime(m["timestamp"], "%Y-%m-%dT%H:%M:%S%z").astimezone(BERLIN)
        reach = mt.get("reach")
        inter = mt.get("total_interactions", (m.get("like_count") or 0) + (m.get("comments_count") or 0))
        row = {"date": ts.strftime("%Y-%m-%d"), "weekday": WD[ts.weekday()], "hour": ts.hour,
               "title": (m.get("caption") or "").split("\n")[0][:60], "permalink": m.get("permalink"), **info,
               "likes": m.get("like_count"), "comments": m.get("comments_count"), "reach": reach, "views": mt.get("views"),
               "saved": mt.get("saved"), "shares": mt.get("shares"), "interactions": inter,
               "profile_visits": mt.get("profile_visits"), "follows": mt.get("follows"),
               "avg_watch_s": round(mt["ig_reels_avg_watch_time"] / 1000, 1) if mt.get("ig_reels_avg_watch_time") else None}
        if reach: row.update(er=round(inter / reach, 3), save_rate=round((mt.get("saved") or 0) / reach, 3),
                             share_rate=round((mt.get("shares") or 0) / reach, 3))
        if reach and followers: row["reach_per_follower"] = round(reach / followers, 2)
        if followers: row["likes_per_100_followers"] = round(100 * (m.get("like_count") or 0) / followers, 2)
        rows.append(row)

    key = "reach" if has_insights else "likes"
    groups = defaultdict(list)
    for r in rows: groups[r["format"]].append(r)
    by_format = {f: {"n": len(rs), **{k: median([r.get(k) for r in rs]) for k in
                 ("reach", "views", "likes", "interactions", "er", "saved", "shares", "save_rate", "share_rate", "reach_per_follower", "avg_watch_s")}}
                 for f, rs in groups.items()}
    by_slot = defaultdict(list)
    for r in rows:
        if r["format"] != "vor Pipeline": by_slot[f'{r["weekday"]} {r["hour"]:02d} Uhr'].append(r.get(key))
    slots = {s: {"n": len(v), key: median(v)} for s, v in sorted(by_slot.items())}
    result = {"made_at": datetime.now(timezone.utc).isoformat(), "snapshot": snaps[-1].name, "has_insights": has_insights,
              "followers": followers, "followers_history": history, "account_week": latest.get("account_week"),
              "errors": latest.get("errors"), "by_format": by_format, "by_slot": slots, "posts": rows}

    out = None
    if "--out" in sys.argv: out = Path(sys.argv[sys.argv.index("--out") + 1])
    else: out = ROOT / "data" / "analytics" / f"{snaps[-1].stem}.json"
    out.parent.mkdir(parents=True, exist_ok=True); out.write_text(json.dumps(result, ensure_ascii=False, indent=1))

    # skeleton for the hub (tab Analytics): the analytics role fills "findings" and "proposals" and may set "note"
    aw = latest.get("account_week") or {}
    pipeline = [r for r in sorted(rows, key=lambda r: r["date"], reverse=True) if r["format"] != "vor Pipeline"][:10]
    report = {"date": snaps[-1].stem, "note": "" if has_insights else "Noch ohne Reichweite, Speichern und Teilen: dem Zugangsschlüssel fehlt die Berechtigung für Statistiken.",
              "kpis": {"followers": followers,
                       "followers_delta": history[-1][1] - history[-2][1] if len(history) > 1 else None,
                       "reach": aw.get("reach"), "interactions": aw.get("total_interactions"), "profile_views": aw.get("profile_views")},
              "findings": [], "proposals": [],
              "by_format": [{"format": f, **{k: g.get(k) for k in ("n", "reach", "er", "saved", "shares", "likes")}}
                            for f, g in sorted(by_format.items(), key=lambda x: -(x[1].get(key) or 0)) if f != "vor Pipeline"],
              "posts": [{k: r.get(k) for k in ("date", "title", "format", "reach", "likes", "saved", "shares", "permalink")} for r in pipeline]}
    if "--report" in sys.argv:
        rp = ROOT / "data" / "analytics" / "report.json"
        rp.write_text(json.dumps(report, ensure_ascii=False, indent=1))

    # short report
    p = print
    p(f"# Analytics {snaps[-1].stem}")
    p(f"Follower: {followers}" + (f" (Verlauf: {', '.join(f'{d} {n}' for d, n in history[-6:])})" if len(history) > 1 else ""))
    if latest.get("account_week"): p("Konto, letzte 7 Tage: " + ", ".join(f"{k} {v}" for k, v in latest["account_week"].items()))
    if not has_insights: p("Keine Insights (Berechtigung fehlt oder kein Abruf): nur Likes und Kommentare.")
    p(f"\n## Nach Format (Median, Basis {key})")
    for f, g in sorted(by_format.items(), key=lambda x: -(x[1].get(key) or 0)):
        vals = ", ".join(f"{k} {v}" for k, v in g.items() if k != "n" and v is not None)
        p(f"- {f} (n={g['n']}{', zu wenig Daten' if g['n'] < 3 else ''}): {vals}")
    p("\n## Posts")
    for r in sorted(rows, key=lambda r: r["date"], reverse=True):
        if r["format"] == "vor Pipeline" and r["date"] < "2026-11-01": continue
        bits = [f"{k} {r[k]}" for k in ("reach", "views", "likes", "comments", "saved", "shares", "er", "avg_watch_s", "follows") if r.get(k) is not None]
        p(f"- {r['date']} {r['weekday']} {r['hour']:02d} Uhr, {r['format']}, {r['title']}: {', '.join(bits)}")
    p(f"\n## Posting-Zeit (Median {key})")
    for s, g in slots.items(): p(f"- {s}: {g[key]} (n={g['n']})")
    if latest.get("errors"): p(f"\nFehler beim Abruf: {len(latest['errors'])} (siehe {snaps[-1].name})")


if __name__ == "__main__":
    main()
