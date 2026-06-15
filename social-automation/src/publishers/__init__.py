"""Publisher factory + bulk CSV export for scheduler tools (Buffer / Publer /
Make / n8n) so the queue can be imported even with zero API access."""
import csv
import os

from .facebook import FacebookPublisher
from .instagram import InstagramPublisher
from .twitter import TwitterPublisher
from .pinterest import PinterestPublisher

_MAP = {
    "facebook": FacebookPublisher,
    "instagram": InstagramPublisher,
    "twitter": TwitterPublisher,
    "pinterest": PinterestPublisher,
}

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def get_publisher(platform, env=None):
    return _MAP[platform](env=env)


def all_publishers(env=None):
    return {p: cls(env=env) for p, cls in _MAP.items()}


def export_csv(plan, path):
    """Write a scheduler-agnostic CSV (works with Buffer/Publer/Make imports)."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    cols = ["date", "time", "platform", "variant", "category", "tool_slug",
            "title", "caption", "hashtags", "tracked_url", "image"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for p in plan:
            row = dict(p)
            row["hashtags"] = " ".join(p.get("hashtags", []))
            w.writerow(row)
    return path
