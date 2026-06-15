"""
Scheduler — turns the 597-tool catalog into a daily plan of `daily_total`
posts spread across networks, honouring:

  * per-platform daily volume (config.distribution, must sum to daily_total),
  * platform/audience affinity (only route a tool to networks that fit),
  * priority + seasonal boost (Christmas in Q4, etc.),
  * round-robin rotation so every eligible tool airs before any repeats,
  * no duplicate tool on the same calendar day,
  * optimal posting times per platform.

The plan is deterministic for a given start date (great for review / re-runs)
but rotates across days so the feed stays fresh for ~3 months before repeats.
"""
import datetime as dt
import hashlib

from . import config, captions
from .catalog import load as load_catalog

PLATFORMS = ["pinterest", "facebook", "instagram", "twitter"]


def _day_index(date: dt.date) -> int:
    return (date - dt.date(2026, 1, 1)).days


def _season_active(category_season, date: dt.date):
    """Return True if a tool's season is in-window for `date`."""
    if not category_season:
        return False
    if category_season == "q4":
        return (date.month == 10) or (date.month == 11) or (date.month == 12 and date.day <= 26)
    if category_season == "ramadan":
        # Approx Ramadan window (shifts yearly ~11 days earlier); tune in config.
        start, end = dt.date(date.year, 2, 18), dt.date(date.year, 3, 20)
        return start <= date <= end
    return False


def _score(tool, platform):
    aff = tool["affinity"].get(platform, 0)
    return aff * 2 + tool["priority"]


def _interleaved_ring(tools, platform):
    """Build a rotation ring for a platform: tools with affinity>=2, ordered by
    score but interleaved across categories so we never post 50 math tools in a
    row. Stable order => deterministic rotation."""
    elig = [t for t in tools if t["affinity"].get(platform, 0) >= 2]
    # bucket by category, order each bucket by score desc then slug
    buckets = {}
    for t in elig:
        buckets.setdefault(t["category"], []).append(t)
    for cat in buckets:
        buckets[cat].sort(key=lambda t: (-_score(t, platform), t["slug"]))
    # category order by best score in bucket
    cat_order = sorted(buckets, key=lambda c: -max(_score(t, platform) for t in buckets[c]))
    ring, i = [], 0
    while any(buckets.values()):
        cat = cat_order[i % len(cat_order)]
        if buckets[cat]:
            ring.append(buckets[cat].pop(0))
        i += 1
        if i > len(elig) * 2 + 10:
            break
    return ring


def _season_pool(tools, season, platform):
    pool = [t for t in tools if t["season"] == season and t["affinity"].get(platform, 0) >= 2]
    pool.sort(key=lambda t: (-_score(t, platform), t["slug"]))
    return pool


def build_plan(start_date: dt.date, days: int = 7):
    cfg = config.load()
    data = load_catalog()
    tools = data["tools"]
    distribution = cfg["distribution"]
    times = cfg["posting_times"]
    default_variant = cfg["default_variant"]
    season_share = 0.4  # fraction of a platform's daily posts reserved for an active season

    rings = {p: _interleaved_ring(tools, p) for p in PLATFORMS}

    # Continuous per-platform cursors guarantee no same-platform repeat until the
    # whole ring is aired. Seed from the start date so plans are reproducible.
    di0 = _day_index(start_date)
    cursor = {p: (di0 * max(1, distribution.get(p, 1))) % max(1, len(rings[p]))
              for p in PLATFORMS}
    used_global = {p: set() for p in PLATFORMS}     # slugs aired on p this horizon
    season_cursor = {}                              # (platform, season) -> int

    plan = []
    for d in range(days):
        date = start_date + dt.timedelta(days=d)
        di = _day_index(date)
        used_today = set()
        for platform in PLATFORMS:
            n = distribution.get(platform, 0)
            if n == 0:
                continue
            slots = times.get(platform, [])
            ring = rings[platform]
            chosen = []

            # --- seasonal reservation (own cursor per platform+season) ---
            active_seasons = {t["season"] for t in tools
                              if t["season"] and _season_active(t["season"], date)}
            if active_seasons:
                n_season = round(n * season_share)
                for season in sorted(active_seasons):
                    pool = _season_pool(tools, season, platform)
                    if not pool:
                        continue
                    key = (platform, season)
                    season_cursor.setdefault(key, (di0 * max(1, n_season)) % len(pool))
                    guard = 0
                    while len([c for c in chosen]) < n_season and guard < len(pool) * 2:
                        cand = pool[season_cursor[key] % len(pool)]
                        season_cursor[key] += 1
                        guard += 1
                        if cand["slug"] in used_today:
                            continue
                        chosen.append(cand)
                        used_today.add(cand["slug"])

            # --- fill the rest from the rotation ring via continuous cursor ---
            guard = 0
            while len(chosen) < n and ring and guard < len(ring) * 2:
                cand = ring[cursor[platform] % len(ring)]
                cursor[platform] += 1
                guard += 1
                slug = cand["slug"]
                if slug in used_today:
                    continue
                if slug in used_global[platform] and len(used_global[platform]) < len(ring):
                    continue  # don't repeat on this platform until ring exhausted
                chosen.append(cand)
                used_today.add(slug)
                used_global[platform].add(slug)

            for idx, tool in enumerate(chosen):
                slot = slots[idx % len(slots)] if slots else "12:00"
                variant = default_variant[platform]
                cap = captions.caption(tool, platform, seed=di)
                post_id = hashlib.md5(
                    f"{date}|{platform}|{tool['slug']}".encode()).hexdigest()[:12]
                plan.append({
                    "post_id": post_id,
                    "date": date.isoformat(),
                    "time": slot,
                    "datetime_local": f"{date.isoformat()} {slot}",
                    "platform": platform,
                    "variant": variant,
                    "tool_slug": tool["slug"],
                    "tool_title": tool["title"],
                    "category": tool["category"],
                    "tool_url": tool["url"],
                    "tracked_url": cap["tracked_url"],
                    "title": cap["title"],
                    "caption": cap["text"],
                    "hashtags": cap["hashtags"],
                    "angle": cap["angle"],
                    "char_count": cap["char_count"],
                    "image": None,  # filled by the pipeline when rendered
                })
    plan.sort(key=lambda p: (p["date"], p["time"], p["platform"]))
    return plan
