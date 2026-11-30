"""Pull total Instagram views for the account's videos and write stats.json.

Runs in GitHub Actions (see .github/workflows/instagram-stats.yml) with a long-lived
Instagram User access token in the IG_TOKEN secret (Instagram API with Instagram Login,
permissions: instagram_business_basic + instagram_business_manage_insights; the account
must be a professional (creator or business) account). Standard library only.

Local test:  IG_TOKEN=... python scripts/sync_instagram.py
"""
import datetime as dt
import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://graph.instagram.com/v22.0"
OUT = Path(__file__).resolve().parents[1] / "stats.json"
SINCE = "2026-12-01"          # only count the series' posts


def get(path, **params):
    params["access_token"] = os.environ["IG_TOKEN"]
    url = path if path.startswith("http") else f"{API}/{path}?{urllib.parse.urlencode(params)}"
    with urllib.request.urlopen(url, timeout=20) as r:
        return json.load(r)


def main():
    if not os.environ.get("IG_TOKEN"):
        sys.exit("IG_TOKEN not set")
    media, page = [], get("me/media", fields="id,media_type,media_product_type,timestamp,permalink", limit=100)
    while True:
        media += page.get("data", [])
        nxt = page.get("paging", {}).get("next")
        if not nxt:
            break
        page = get(nxt)
    videos = [m for m in media if m.get("media_type") == "VIDEO" and m["timestamp"][:10] >= SINCE]
    per_post, total = [], 0
    for m in videos:
        try:
            ins = get(f"{m['id']}/insights", metric="views")
            v = int(ins["data"][0]["values"][0]["value"])
        except Exception as e:              # one bad post shouldn't kill the sync
            print(f"skip {m['id']}: {e}", file=sys.stderr)
            continue
        total += v
        per_post.append({"id": m["id"], "permalink": m.get("permalink"), "timestamp": m["timestamp"], "views": v})
    stats = {"instagram": {"total_views": total, "posts": len(per_post),
                           "updated": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                           "per_post": sorted(per_post, key=lambda x: x["timestamp"])}}
    OUT.write_text(json.dumps(stats, indent=2) + "\n")
    print(f"{len(per_post)} videos, {total} views")


if __name__ == "__main__":
    main()
