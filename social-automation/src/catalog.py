"""
Tool catalog: pulls every calculator/tool from the live CalcaTools WordPress
REST API, enriches each with social metadata, and writes a committed snapshot
(data/catalog.json) so the engine runs fully offline in CI / dry-run.

Usage:
    python -m src.catalog --refresh    # re-pull live and rewrite the snapshot
    python -m src.catalog --stats      # print catalog stats from the snapshot
"""
import argparse
import html
import json
import os
import re
import time

try:
    import requests
except ImportError:  # snapshot-only mode does not need requests
    requests = None

from .categories import meta_for

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SNAPSHOT = os.path.join(ROOT, "data", "catalog.json")

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124 Safari/537.36")
API = "https://calcatools.com/wp-json/wp/v2"
HOME = "https://calcatools.com"


def _clean(text: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", text or "")).strip()


def fetch_live():
    """Return (tools, categories) pulled live from WordPress REST."""
    if requests is None:
        raise RuntimeError("requests is required for --refresh")
    headers = {"User-Agent": UA}
    cats = {}
    r = requests.get(f"{API}/tool_category",
                     params={"per_page": 100, "_fields": "id,slug,name,count"},
                     headers=headers, timeout=40)
    r.raise_for_status()
    for c in r.json():
        cats[c["id"]] = {"slug": c["slug"], "name": _clean(c["name"]), "count": c["count"]}

    tools, page = [], 1
    while True:
        r = requests.get(f"{API}/tool",
                         params={"per_page": 100, "page": page,
                                 "_fields": "id,slug,link,title,tool_category"},
                         headers=headers, timeout=40)
        if r.status_code != 200:
            break
        data = r.json()
        if not data:
            break
        for t in data:
            tools.append({
                "id": t["id"],
                "slug": t["slug"],
                "url": t["link"],
                "title": _clean(t["title"]["rendered"]),
                "cat_ids": t.get("tool_category", []),
            })
        if len(data) < 100:
            break
        page += 1
        time.sleep(1)
    return tools, cats


def _name_to_keyword(title: str) -> str:
    """A search-style keyword phrase from the tool title."""
    t = re.sub(r"\s*\(.*?\)\s*", " ", title).strip()
    return t.lower()


def enrich(tools, cats):
    out = []
    for t in tools:
        slugs = [cats.get(cid, {}).get("slug", "") for cid in t.get("cat_ids", [])]
        slugs = [s for s in slugs if s]
        primary = slugs[0] if slugs else "tools"
        m = meta_for(primary)
        title = t["title"]
        out.append({
            "id": t["id"],
            "slug": t["slug"],
            "title": title,
            "keyword": _name_to_keyword(title),
            "url": t["url"],
            "category": primary,
            "category_label": m["label"],
            "emoji": m["emoji"],
            "value": m["value"],
            "priority": m["priority"],
            "season": m["season"],
            "affinity": m["affinity"],
            "all_categories": slugs,
        })
    return out


def build_snapshot(raw_path=None):
    """Build data/catalog.json. If raw_path is given, enrich that raw dump
    instead of hitting the network (used for the initial build)."""
    if raw_path and os.path.exists(raw_path):
        raw = json.load(open(raw_path))
        tools = [{"id": x["id"], "slug": x["slug"], "url": x["link"],
                  "title": _clean(x["title"]), "cat_ids": x.get("cat_ids", [])}
                 for x in raw["tools"]]
        cats = {int(k): v for k, v in raw["categories"].items()}
    else:
        tools, cats = fetch_live()
    enriched = enrich(tools, cats)
    payload = {
        "source": HOME,
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "tool_count": len(enriched),
        "categories": {v["slug"]: {"name": v["name"], "count": v["count"]}
                       for v in cats.values()},
        "tools": enriched,
    }
    os.makedirs(os.path.dirname(SNAPSHOT), exist_ok=True)
    json.dump(payload, open(SNAPSHOT, "w"), indent=2, ensure_ascii=False)
    return payload


def load():
    with open(SNAPSHOT, encoding="utf-8") as f:
        return json.load(f)


def _stats():
    data = load()
    from collections import Counter
    c = Counter(t["category"] for t in data["tools"])
    print(f"{data['tool_count']} tools  |  generated {data['generated_at']}")
    for cat, n in c.most_common():
        print(f"  {cat:<24} {n}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true", help="re-pull live & rewrite snapshot")
    ap.add_argument("--raw", help="path to a raw catalog dump to enrich offline")
    ap.add_argument("--stats", action="store_true")
    args = ap.parse_args()
    if args.refresh or args.raw:
        p = build_snapshot(raw_path=args.raw)
        print(f"snapshot written: {p['tool_count']} tools -> {SNAPSHOT}")
    elif args.stats:
        _stats()
    else:
        _stats()
