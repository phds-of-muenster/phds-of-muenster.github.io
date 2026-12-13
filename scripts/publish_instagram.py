"""Publish approved posts from queue/ to Instagram (runs in GitHub Actions).

Each queue item is a folder queue/<YYYY-MM-DD>_<ID>/ with:
  post.json   {"id", "publish_at" (ISO 8601 with offset), "caption", "alt_text", "story": true|false,
               optional "type": "reel", "trial": "MANUAL"|"SS_PERFORMANCE" (reels only)}
  post.jpg    1080x1350 JPEG            (image posts)
  slide_01.jpg ... slide_10.jpg          (photo carousel, "type": "carousel"; slide_01 is the cover)
  story.jpg   1080x1920 JPEG (optional)  (image posts)
  post.mp4    1080x1920 H.264 + AAC     (reels; the same video also goes to the story)
  cover.jpg   1080x1920 JPEG (optional)  (reel cover)
Only Claude's Instagram-Manager role writes queue items, and only for posts Paul set to "Freigegeben".
Due items are published once; the result goes to published/<folder>.json and the queue folder is removed.

Env: IG_TOKEN (secret), IG_USER_ID (optional), RAW_BASE (public base URL of the repo files),
     IG_API_HOST (default graph.facebook.com = Instagram API with Unified Login; graph.instagram.com = Instagram Login),
     IG_API_VERSION (default v23.0), DRY_RUN=1 to only print, CHECK=1 to only verify the token and print the account,
     FEED=1 to only write published/feed.json (last 25 posts, only if something was published since the last snapshot with permalink, time, likes, comments; read-only).
API: create container, wait until FINISHED, media_publish.
"""
import json, os, sys, time, shutil, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VER = os.environ.get("IG_API_VERSION", "v23.0")
HOST = os.environ.get("IG_API_HOST") or ("graph.instagram.com" if os.environ.get("IG_TOKEN","").startswith("IG") else "graph.facebook.com")
API = f"https://{HOST}/{VER}"
TOKEN = os.environ.get("IG_TOKEN", "")
RAW = os.environ.get("RAW_BASE", "").rstrip("/")
DRY = os.environ.get("DRY_RUN") == "1"

PAUSE = ROOT / "published" / "api_pause.json"
STOP_CODES = {4, 17, 32, 190, 200, 368, 613}  # rate limits, token, permission/blocked, temporarily blocked

class ApiStop(RuntimeError):
    pass

def call(method, path, **params):
    """One Graph API call. Paul, 6.12.: the developer account was blocked for activity, so calls are kept to a minimum.
    Any rate-limit, token or 'blocked' answer writes published/api_pause.json and stops all further calls
    (every later run skips the API until the file is deleted or CHECK=1 succeeds)."""
    params["access_token"] = TOKEN
    data = urllib.parse.urlencode(params).encode()
    url = f"{API}/{path}"
    req = urllib.request.Request(url + ("?" + data.decode() if method == "GET" else ""), data=None if method == "GET" else data, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        body = e.read().decode()[:400]
        try: code = json.loads(body).get("error", {}).get("code")
        except Exception: code = None
        if code in STOP_CODES:
            PAUSE.parent.mkdir(exist_ok=True)
            PAUSE.write_text(json.dumps({"since": datetime.now(timezone.utc).isoformat(), "call": f"{method} {path}",
                                         "error": body}, ensure_ascii=False, indent=1))
            raise ApiStop(f"{method} {path}: {e.code} {body} (API paused, see published/api_pause.json)")
        raise RuntimeError(f"{method} {path}: {e.code} {body}")

def wait_ready(container, tries=12):
    """Poll the container status calmly: first look after 10 s, then every 10 s."""
    for _ in range(tries):
        time.sleep(10)
        st = call("GET", container, fields="status_code").get("status_code")
        if st == "FINISHED": return
        if st in ("ERROR", "EXPIRED"): raise RuntimeError(f"container {container}: {st}")
    raise RuntimeError(f"container {container}: timeout")

def rupload(container, path):
    """Resumable upload of a local video straight to Meta (no public URL needed)."""
    data = path.read_bytes()
    req = urllib.request.Request(f"https://rupload.facebook.com/ig-api-upload/{VER}/{container}", data=data, method="POST",
                                 headers={"Authorization": f"OAuth {TOKEN}", "offset": "0", "file_size": str(len(data))})
    try:
        with urllib.request.urlopen(req, timeout=300) as r: return json.loads(r.read())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"rupload: {e.code} {e.read().decode()[:400]}")

def publish_reel(user, folder, meta, rel):
    params = {"media_type": "REELS", "upload_type": "resumable", "caption": meta["caption"], "share_to_feed": "true"}
    if (folder / "cover.jpg").exists(): params["cover_url"] = f"{RAW}/{rel}/cover.jpg"
    if meta.get("trial"): params["trial_params"] = json.dumps({"graduation_strategy": meta["trial"]})
    if DRY:
        print("DRY reel", folder / "post.mp4"); return {"dry_run": True}
    c = call("POST", f"{user}/media", **params)["id"]; rupload(c, folder / "post.mp4"); wait_ready(c, tries=36)
    media = call("POST", f"{user}/media_publish", creation_id=c)["id"]
    res = {"media_id": media, "permalink": call("GET", media, fields="permalink").get("permalink")}
    if meta.get("story") and not meta.get("trial"):
        try:
            s = call("POST", f"{user}/media", media_type="STORIES", upload_type="resumable")["id"]
            rupload(s, folder / "post.mp4"); wait_ready(s, tries=60)
            res["story_id"] = call("POST", f"{user}/media_publish", creation_id=s)["id"]
        except RuntimeError as e:
            res["story_error"] = str(e)
    return res

def publish(user, folder, meta):
    rel = folder.relative_to(ROOT).as_posix()
    if meta.get("type") == "reel":
        return publish_reel(user, folder, meta, rel)
    slides = sorted(folder.glob("slide_*.jpg"))
    if meta.get("type") == "carousel" or slides:  # photo carousel (Paul, 13.12.): slide_01.jpg is the cover
        if DRY:
            print("DRY carousel", [f"{RAW}/{rel}/{f.name}" for f in slides]); return {"dry_run": True}
        kids = []
        for f in slides[:10]:
            k = call("POST", f"{user}/media", image_url=f"{RAW}/{rel}/{f.name}", is_carousel_item="true")["id"]
            wait_ready(k); kids.append(k)
        c = call("POST", f"{user}/media", media_type="CAROUSEL", children=",".join(kids), caption=meta["caption"])["id"]
        wait_ready(c)
    else:
        params = {"image_url": f"{RAW}/{rel}/post.jpg", "caption": meta["caption"]}
        if meta.get("alt_text"): params["alt_text"] = meta["alt_text"]
        if DRY:
            print("DRY", params["image_url"]); return {"dry_run": True}
        c = call("POST", f"{user}/media", **params)["id"]; wait_ready(c)
    media = call("POST", f"{user}/media_publish", creation_id=c)["id"]
    res = {"media_id": media, "permalink": call("GET", media, fields="permalink").get("permalink")}
    if meta.get("story") and (folder / "story.jpg").exists():
        try:
            s = call("POST", f"{user}/media", image_url=f"{RAW}/{rel}/story.jpg", media_type="STORIES")["id"]; wait_ready(s)
            res["story_id"] = call("POST", f"{user}/media_publish", creation_id=s)["id"]
        except RuntimeError as e:  # stories need a business account; the post itself is already live
            res["story_error"] = str(e)
    return res

def find_user():
    if HOST == "graph.instagram.com":
        return call("GET", "me", fields="user_id")["user_id"]
    data = call("GET", "me/assigned_instagram_accounts").get("data") or []
    if not data: raise RuntimeError("no Instagram account assigned to this token")
    return data[0]["id"]

def pending(now=None):
    """Queue items still to publish: (publish_at, folder, meta). With NO_RETRY=1 an item whose last try failed is left out."""
    items = []
    for meta_file in sorted((ROOT / "queue").glob("*/post.json")):
        folder = meta_file.parent; meta = json.loads(meta_file.read_text())
        res = ROOT / "published" / f"{folder.name}.json"
        # a failed post is never retried automatically (Paul, 6.12.): delete published/<folder>.json to try again
        if res.exists() and json.loads(res.read_text()).get("status") == "error":
            continue
        items.append((datetime.fromisoformat(meta["publish_at"]).astimezone(timezone.utc), folder, meta))
    return items

def main():
    if "--next" in sys.argv:  # epoch seconds of the earliest pending post, empty if none (no token needed)
        items = [] if PAUSE.exists() else pending()
        print(int(min(i[0] for i in items).timestamp()) if items else ""); return
    if not TOKEN and not DRY: sys.exit("IG_TOKEN missing")
    check = os.environ.get("CHECK") == "1"
    if PAUSE.exists() and not check:
        print(f"API paused since {json.loads(PAUSE.read_text()).get('since')}: no calls. Run the check workflow once the account is fine."); return
    if not check and not os.environ.get("FEED") and not os.environ.get("CHECK_REEL"):
        now = datetime.now(timezone.utc)
        if not any(at <= now for at, _, _ in pending()):
            print("nothing due: no API calls"); return
    user = os.environ.get("IG_USER_ID") or ("me" if DRY else find_user())
    if check:
        info = call("GET", user, fields="username")
        if PAUSE.exists(): PAUSE.unlink()
        print(f"OK: token works for @{info.get('username')} (IG user id {user}, host {HOST}); API pause cleared"); return
    if os.environ.get("FEED") == "1":  # read-only snapshot of the live feed for the Quality-Manager
        feed = ROOT / "published" / "feed.json"
        last = json.loads(feed.read_text()).get("fetched_at", "") if feed.exists() else ""
        new_posts = [f for f in (ROOT / "published").glob("*.json") if f.name not in ("feed.json", "api_pause.json")
                     and json.loads(f.read_text()).get("status") == "published" and json.loads(f.read_text()).get("at", "") > last]
        if last and not new_posts:
            print("feed: nothing published since the last snapshot, no API call"); return
        items = call("GET", f"{user}/media", limit=25,
                     fields="id,caption,media_type,permalink,timestamp,like_count,comments_count").get("data") or []
        out = ROOT / "published" / "feed.json"; out.parent.mkdir(exist_ok=True)
        out.write_text(json.dumps({"fetched_at": datetime.now(timezone.utc).isoformat(), "media": items}, ensure_ascii=False, indent=1))
        print(f"feed: {len(items)} item(s)"); return
    if os.environ.get("CHECK_REEL"):  # upload + process a reel container WITHOUT publishing (containers expire unused)
        folder = ROOT / os.environ["CHECK_REEL"]
        c = call("POST", f"{user}/media", media_type="REELS", upload_type="resumable", caption="test (not published)")["id"]
        rupload(c, folder / "post.mp4"); wait_ready(c, tries=60)
        print(f"OK: reel container {c} processed (FINISHED), not published"); return
    now = datetime.now(timezone.utc); done = 0
    for at, folder, meta in pending():
        if at > now: continue
        out = ROOT / "published" / f"{folder.name}.json"
        try:
            res = publish(user, folder, meta); res.update(status="published")
        except Exception as e:
            res = {"status": "error", "error": str(e)}
        res.update(id=meta.get("id"), folder=folder.name, at=now.isoformat())
        out.write_text(json.dumps(res, ensure_ascii=False, indent=1)); print(json.dumps(res, ensure_ascii=False))
        if PAUSE.exists():
            print("API paused: stopping, no further calls"); break
        if res["status"] == "published" and not DRY:
            shutil.rmtree(folder)
        done += 1
    print(f"processed {done} item(s)")

if __name__ == "__main__":
    main()
