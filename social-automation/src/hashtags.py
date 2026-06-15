"""Hashtag selection. Combines category hashtags, a tool-derived tag, and a
small branded set, deduped and capped to each platform's recommended count.
Pinterest/Twitter want few; Instagram wants a mid-size block."""
import re

from .categories import meta_for

BRAND_TAGS = ["#calcatools", "#freetools", "#onlinecalculator"]
# Words we never turn into a hashtag (too generic / noisy).
_STOP = {"calculator", "tool", "online", "free", "the", "and", "for", "with",
         "your", "ai", "by", "of", "to", "a", "an"}


def tool_tag(title: str):
    """Derive one clean CamelCase hashtag from the tool name, e.g.
    'Compound Interest Calculator' -> '#CompoundInterest'."""
    words = re.sub(r"[^A-Za-z0-9 ]", " ", title).split()
    keep = [w for w in words if w.lower() not in _STOP]
    if not keep:
        keep = words[:2]
    camel = "".join(w[:1].upper() + w[1:] for w in keep[:3])
    return "#" + camel if camel else None


def for_post(tool: dict, platform: str, count: int):
    cat = meta_for(tool["category"])
    pool = []
    tt = tool_tag(tool["title"])
    if tt:
        pool.append(tt)
    pool.extend(cat["hashtags"])
    pool.extend(BRAND_TAGS)

    seen, out = set(), []
    for h in pool:
        key = h.lower()
        if key in seen:
            continue
        seen.add(key)
        out.append(h)
        if len(out) >= count:
            break
    return out
