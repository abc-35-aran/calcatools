"""
CalcaTools social automation — command line.

  python -m src.cli status
  python -m src.cli plan --start 2026-06-16 --days 7
  python -m src.cli publish --start 2026-06-16 --days 1            # dry-run unless tokens set
  python -m src.cli publish --start 2026-06-16 --days 1 --due      # cron mode: only past-due posts
  python -m src.cli refresh-catalog
"""
import argparse
import datetime as dt
import json
from collections import Counter

from . import pipeline, catalog, config


def _load_env():
    """Load .env (if present) into a dict without extra deps."""
    import os
    env = dict(os.environ)
    root = config.ROOT
    p = os.path.join(root, ".env")
    if os.path.exists(p):
        for line in open(p):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def cmd_status(args):
    env = _load_env()
    data = catalog.load()
    print(f"Catalog: {data['tool_count']} tools (generated {data['generated_at']})")
    cfg = config.load()
    print(f"Daily plan: {cfg['daily_total']} posts/day -> {cfg['distribution']}")
    print("Publishers:")
    for p, s in pipeline.publisher_status(env=env).items():
        print(f"  {p:<11} {s}")


def cmd_plan(args):
    plan, plan_path, csv_path = pipeline.generate(
        start=args.start, days=args.days, render_images=not args.no_images)
    by_plat = Counter(p["platform"] for p in plan)
    by_day = Counter(p["date"] for p in plan)
    print(f"Built {len(plan)} posts over {args.days} day(s)")
    print("  per platform:", dict(by_plat))
    print("  per day:", dict(sorted(by_day.items())))
    print(f"  plan:  {plan_path}")
    print(f"  csv:   {csv_path}")
    if not args.no_images:
        print(f"  images rendered: {sum(1 for p in plan if p.get('image'))}")


def cmd_publish(args):
    env = _load_env()
    plan, _, _ = pipeline.generate(start=args.start, days=args.days,
                                   render_images=True)
    results = pipeline.run_publish(plan, env=env, only_due=args.due)
    ok = sum(1 for r in results if r.get("ok"))
    live = sum(1 for r in results if r.get("mode") == "live")
    print(f"Processed {len(results)} posts | ok={ok} | live={live} | "
          f"dry-run={len(results) - live}")
    for r in results[:5]:
        print("  ", r.get("platform"), r.get("mode"),
              r.get("queue_file") or r.get("remote_id") or r.get("error"))


def cmd_refresh(args):
    p = catalog.build_snapshot()
    print(f"Refreshed catalog: {p['tool_count']} tools")


def main():
    ap = argparse.ArgumentParser(prog="calcatools-social")
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("status"); s.set_defaults(func=cmd_status)

    p = sub.add_parser("plan")
    p.add_argument("--start", help="YYYY-MM-DD (default: today)")
    p.add_argument("--days", type=int, default=7)
    p.add_argument("--no-images", action="store_true")
    p.set_defaults(func=cmd_plan)

    pub = sub.add_parser("publish")
    pub.add_argument("--start", help="YYYY-MM-DD (default: today)")
    pub.add_argument("--days", type=int, default=1)
    pub.add_argument("--due", action="store_true", help="cron mode: only post past-due items")
    pub.set_defaults(func=cmd_publish)

    r = sub.add_parser("refresh-catalog"); r.set_defaults(func=cmd_refresh)

    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
