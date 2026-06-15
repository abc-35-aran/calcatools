"""
Pipeline: orchestrates catalog -> schedule -> images -> captions -> queue/publish.

Outputs (in out/):
  plan_<start>_<days>d.json   full structured plan
  schedule.csv                Buffer/Publer/Make-importable rows
  images/*.png                platform-spec rendered cards
  queue/*.json                per-post intended API payloads (dry-run) or results
"""
import datetime as dt
import json
import os

from . import scheduler, images, publishers, config

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "out")


def _parse_date(s):
    return dt.date.fromisoformat(s) if s else dt.date.today()


def generate(start=None, days=7, render_images=True):
    start_date = _parse_date(start)
    plan = scheduler.build_plan(start_date, days)
    if render_images:
        for post in plan:
            tool = {
                "slug": post["tool_slug"], "title": post["tool_title"],
                "category": post["category"], "emoji": _emoji(post["category"]),
            }
            post["image"] = images.render(tool, post["platform"], post["variant"])
    os.makedirs(OUT, exist_ok=True)
    plan_path = os.path.join(OUT, f"plan_{start_date.isoformat()}_{days}d.json")
    json.dump(plan, open(plan_path, "w"), indent=2, ensure_ascii=False)
    csv_path = publishers.export_csv(plan, os.path.join(OUT, "schedule.csv"))
    return plan, plan_path, csv_path


def _emoji(category):
    from .categories import meta_for
    return meta_for(category)["emoji"]


def run_publish(plan, env=None, only_due=False, now=None):
    """Push each post through its publisher (dry-run unless tokens present).
    `only_due` posts only items whose scheduled datetime <= now (cron mode)."""
    env = env or os.environ
    pubs = publishers.all_publishers(env=env)
    now = now or dt.datetime.now()
    results = []
    for post in plan:
        if only_due:
            when = dt.datetime.fromisoformat(post["datetime_local"])
            if when > now:
                continue
        if not post.get("image"):
            tool = {"slug": post["tool_slug"], "title": post["tool_title"],
                    "category": post["category"], "emoji": _emoji(post["category"])}
            post["image"] = images.render(tool, post["platform"], post["variant"])
        res = pubs[post["platform"]].publish(post, post["image"])
        results.append(res)
    return results


def publisher_status(env=None):
    return {p: pub.status() for p, pub in publishers.all_publishers(env=env).items()}
