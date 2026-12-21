"""Weekly Instagram insights snapshot (read-only; runs only in GitHub Actions, workflow "Instagram insights").

Paul, 21.12.: weekly analytics and optimisation. Never posts, never changes anything on Instagram.
Writes data/insights/<YYYY-MM-DD>.json and data/insights/latest.json:
  {"fetched_at", "account": {followers_count, follows_count, media_count},
   "account_week": {metric: value, ...}            last 7 days (reach, views, accounts_engaged, ...),
   "media": [{id, timestamp, media_type, media_product_type, permalink, caption, like_count, comments_count,
              "metrics": {reach, views, saved, shares, total_interactions, ...}}],
   "errors": [...]}

API thrift (Anleitung Zeile 58): about 1 + 1 + 1 + one call per post (posts of the last DAYS days, at most MAX),
a second call per post only if Instagram rejects a metric. A pause file (published/api_pause.json) means no calls.
Rate-limit, token or "blocked" answers write the pause file like publishing does. A missing insights permission
(codes 10 and 200 on an insights call) does NOT pause publishing: it is recorded in "errors" and the run stops.
Env: IG_TOKEN, IG_USER_ID, IG_API_HOST, IG_API_VERSION (as publish_instagram.py), DAYS (default 60), MAX (default 25).
"""
import json, os, sys, time
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import publish_instagram as pi  # same host, version, token and pause file

ROOT = pi.ROOT
OUT = ROOT / "data" / "insights"
DAYS = int(os.environ.get("DAYS", "60"))
MAX = int(os.environ.get("MAX", "25"))
NO_PAUSE = {10, 200}           # permission errors on insights: record, stop insights, keep publishing running
PAUSE_CODES = pi.STOP_CODES - NO_PAUSE

FEED_METRICS = ["reach", "views", "saved", "shares", "total_interactions", "profile_visits", "follows"]
REEL_METRICS = ["reach", "views", "saved", "shares", "total_interactions", "ig_reels_avg_watch_time", "ig_reels_video_view_total_time"]
BASIC = ["reach", "saved", "shares", "total_interactions"]
ACCOUNT_METRICS = ["reach", "views", "accounts_engaged", "total_interactions", "profile_views", "website_clicks"]


class NoPermission(RuntimeError):
    pass


def get(path, **params):
    """GET with the insights error policy. Returns (json, error_code_or_None)."""
    params["access_token"] = pi.TOKEN
    url = f"{pi.API}/{path}?" + pi.urllib.parse.urlencode(params)
    try:
        with pi.urllib.request.urlopen(url, timeout=60) as r:
            return json.loads(r.read()), None
    except pi.urllib.error.HTTPError as e:
        body = e.read().decode()[:400]
        try: code = json.loads(body).get("error", {}).get("code")
        except Exception: code = None
        if code in PAUSE_CODES:
            pi.PAUSE.parent.mkdir(exist_ok=True)
            pi.PAUSE.write_text(json.dumps({"since": datetime.now(timezone.utc).isoformat(), "call": f"GET {path} (insights)",
                                            "error": body}, ensure_ascii=False, indent=1))
            raise pi.ApiStop(f"GET {path}: {e.code} {body} (API paused)")
        if code in NO_PAUSE:
            raise NoPermission(f"GET {path}: {body}")
        return {"error": body}, code


def values(data):
    out = {}
    for m in data.get("data", []):
        if "total_value" in m:
            out[m["name"]] = m["total_value"].get("value")
        elif m.get("values"):
            out[m["name"]] = m["values"][-1].get("value")
    return out


def main():
    if pi.PAUSE.exists():
        print("API paused: no insights calls"); return
    if not pi.TOKEN: sys.exit("IG_TOKEN missing")
    user = os.environ.get("IG_USER_ID") or pi.find_user()
    now = datetime.now(timezone.utc)
    snap = {"fetched_at": now.isoformat(), "account": {}, "account_week": {}, "media": [], "errors": []}
    try:
        acc, err = get(user, fields="followers_count,follows_count,media_count,username")
        snap["account"] = acc if not err else {}
        if err: snap["errors"].append({"call": "account", "error": acc["error"]})
        time.sleep(1)
        since, until = int((now - timedelta(days=7)).timestamp()), int(now.timestamp())
        for metrics in (ACCOUNT_METRICS, ["reach", "accounts_engaged", "total_interactions"]):
            d, err = get(f"{user}/insights", metric=",".join(metrics), period="day", metric_type="total_value",
                         since=since, until=until)
            time.sleep(1)
            if not err:
                snap["account_week"] = values(d); break
            snap["errors"].append({"call": "account insights", "metrics": metrics, "error": d["error"]})
        lst, err = get(f"{user}/media", limit=MAX,
                       fields="id,caption,media_type,media_product_type,permalink,timestamp,like_count,comments_count")
        if err: snap["errors"].append({"call": "media list", "error": lst["error"]}); lst = {"data": []}
        cutoff = now - timedelta(days=DAYS)
        for m in lst.get("data", []):
            ts = datetime.strptime(m["timestamp"], "%Y-%m-%dT%H:%M:%S%z")
            if ts < cutoff: continue
            m["caption"] = (m.get("caption") or "").split("\n")[0][:120]
            wanted = REEL_METRICS if m.get("media_product_type") == "REELS" else FEED_METRICS
            for metrics in (wanted, BASIC):
                time.sleep(1)
                d, err = get(f"{m['id']}/insights", metric=",".join(metrics))
                if not err:
                    m["metrics"] = values(d); break
                m.setdefault("errors", []).append({"metrics": metrics, "error": d["error"]})
            snap["media"].append(m)
    except NoPermission as e:
        snap["errors"].append({"call": "insights", "error": str(e), "note": "insights permission missing; publishing not paused"})
    except pi.ApiStop as e:
        snap["errors"].append({"call": "stopped", "error": str(e)})
    OUT.mkdir(parents=True, exist_ok=True)
    text = json.dumps(snap, ensure_ascii=False, indent=1)
    (OUT / f"{now.astimezone().date().isoformat()}.json").write_text(text)
    (OUT / "latest.json").write_text(text)
    print(f"insights: {len(snap['media'])} post(s), {len(snap['errors'])} error(s)")
    for e in snap["errors"]: print("  ", json.dumps(e, ensure_ascii=False)[:300])


if __name__ == "__main__":
    main()
