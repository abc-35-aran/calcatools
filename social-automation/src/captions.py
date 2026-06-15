"""
Platform-specific, SEO-optimised caption generation.

Each caption is built from:
  - the real tool title + a search-style keyword (front-loaded for SEO),
  - a category value proposition,
  - a rotating "angle" (worked example, did-you-know, tip, myth, ...),
  - a clear CTA + the tool URL with UTM tags,
  - a platform-appropriate hashtag block.

Output is deterministic for a given (tool, platform, seed) so re-runs are
reproducible, but varies across tools/days so the feed never looks templated.
"""
import hashlib
import urllib.parse

from . import config, hashtags
from .categories import meta_for


def _rng_pick(seq, *seed_parts):
    h = hashlib.md5("|".join(str(p) for p in seed_parts).encode()).hexdigest()
    return seq[int(h, 16) % len(seq)]


def build_url(tool: dict, platform: str) -> str:
    brand = config.get("brand")
    src = brand["utm_source_map"].get(platform, platform)
    q = urllib.parse.urlencode({
        "utm_source": src,
        "utm_medium": brand["utm_medium"],
        "utm_campaign": brand["utm_campaign"],
    })
    sep = "&" if "?" in tool["url"] else "?"
    return f"{tool['url']}{sep}{q}"


# ---- Opening hooks keyed by content angle ----
HOOKS = {
    "worked example": [
        "Quick example: {title} does this in one tap 👇",
        "Stop guessing — here's how the {kw} works:",
    ],
    "did you know": [
        "Did you know you can do this for free? 👀",
        "Most people Google this every week. Bookmark it instead 👇",
    ],
    "tip": [
        "Save this for later 📌 {title}",
        "A 10-second job, not a 10-minute one:",
    ],
    "money-saving tip": [
        "Run the numbers before you spend 💸",
        "This could save you real money 👇",
    ],
    "quick self-check": [
        "Find out your number in 10 seconds 👇",
        "Where do you actually stand? Quick check:",
    ],
    "formula explainer": [
        "The formula, explained — with the answer done for you:",
        "Here's the {kw}, step by step 👇",
    ],
    "countdown": [
        "Tick tock ⏳ how many are left?",
        "Don't get caught out — check the countdown 👇",
    ],
    "myth vs math": [
        "Myth vs math 🧮 let the numbers decide:",
        "Think you know the answer? The math says otherwise 👇",
    ],
    "default": [
        "Try this free tool 👇 {title}",
        "One tab, instant answer: {kw}",
    ],
}

CTA = {
    "facebook": ["Try it free (no signup):", "Give it a go:", "Use it here:"],
    "instagram": ["🔗 Free tool — link below / in bio:", "Save this & try it free:", "No login, no ads-wall:"],
    "twitter": ["Free, no login:", "Try it:", "Instant:"],
    "pinterest": ["Use the free tool:", "Open the calculator:", "Try it free:"],
}


def _angle(tool):
    return _rng_pick(meta_for(tool["category"])["angles"], tool["id"], "angle")


def _hook(tool, angle, seed):
    bank = HOOKS.get(angle, HOOKS["default"])
    tmpl = _rng_pick(bank, tool["id"], platform_seed(seed), angle)
    return tmpl.format(title=tool["title"], kw=tool["keyword"])


def platform_seed(seed):
    return seed if seed is not None else 0


def _truncate(text, limit):
    if len(text) <= limit:
        return text
    cut = text[:limit - 1].rsplit(" ", 1)[0]
    return cut + "…"


def caption(tool: dict, platform: str, seed=0) -> dict:
    cfg = config.get("caption", platform) or {}
    meta = meta_for(tool["category"])
    url = build_url(tool, platform)
    angle = _angle(tool)
    hook = _hook(tool, angle, seed)
    value = meta["value"]
    emoji = tool["emoji"]
    tags = hashtags.for_post(tool, platform, cfg.get("hashtags", 3))
    cta = _rng_pick(CTA[platform], tool["id"], platform, seed)

    if platform == "twitter":
        # tight: hook + tool + URL + 2 tags, <= max_chars
        body = f"{emoji} {tool['title']}\n{value}\n{cta} {url}"
        text = _truncate(body, cfg["max_chars"] - (len(" ".join(tags)) + 1))
        text = f"{text}\n{' '.join(tags)}"
        title = tool["title"]

    elif platform == "instagram":
        lines = [
            hook,
            "",
            f"{emoji} {value}",
            f"✅ {tool['title']} — instant, mobile-friendly, no signup.",
            "",
            f"{cta}",
            f"{url}",
            "",
            " ".join(tags),
        ]
        text = _truncate("\n".join(lines), cfg["max_chars"])
        title = tool["title"]

    elif platform == "facebook":
        lines = [
            hook,
            "",
            f"{tool['title']} — {value}",
            f"{cta} {url}",
            "",
            " ".join(tags),
        ]
        text = _truncate("\n".join(lines), cfg["max_chars"])
        title = tool["title"]

    elif platform == "pinterest":
        # Pinterest IS a search engine: keyword-front title + rich description.
        title = _truncate(f"{tool['title']} (Free Online {meta['label']} Tool)",
                          cfg.get("title_max", 100))
        lines = [
            f"{tool['title']} — {value} {emoji}",
            f"Use this free online {meta['label'].lower()} tool for {tool['keyword']} "
            f"calculations in seconds. No signup, works on mobile.",
            f"{cta} {url}",
            " ".join(tags),
        ]
        text = _truncate("\n".join(lines), cfg.get("max_chars", 480))
    else:
        raise ValueError(f"unknown platform {platform}")

    return {
        "platform": platform,
        "tool_slug": tool["slug"],
        "tool_url": tool["url"],
        "tracked_url": url,
        "title": title,
        "text": text,
        "hashtags": tags,
        "angle": angle,
        "char_count": len(text),
    }
