"""
Per-category metadata that drives caption tone, hashtags, image theming,
platform routing and scheduling priority for the CalcaTools social engine.

Platform affinity weights (0-5) decide how often a category is routed to each
network. They encode real audience fit:
  - Pinterest skews planning / finance / health / seasonal / DIY.
  - X (Twitter) skews developer / AI / SEO / quick math utilities.
  - Instagram skews lifestyle / health / money / seasonal visuals.
  - Facebook is the broad catch-all + groups.

`season` lets the scheduler boost time-sensitive clusters in the right window.
"""

# Brand palette (used by the image renderer).
BRAND = {
    "name": "CalcaTools",
    "domain": "calcatools.com",
    "handle": "@calcatools",
    "primary": (37, 99, 235),     # blue-600
    "primary_dark": (30, 58, 138),  # blue-900
    "accent": (16, 185, 129),     # emerald-500
    "ink": (15, 23, 42),          # slate-900
    "paper": (248, 250, 252),     # slate-50
    "muted": (100, 116, 139),     # slate-500
}

CATEGORY_META = {
    "finance-calculators": {
        "label": "Finance",
        "emoji": "💰",
        "theme": (16, 185, 129),
        "value": "Run the numbers before you sign — free, instant, no signup.",
        "angles": ["money-saving tip", "worked example", "myth vs math", "before-you-buy check"],
        "hashtags": ["#personalfinance", "#moneytips", "#budgeting", "#finance", "#savingmoney",
                     "#financialfreedom", "#moneymanagement", "#investing", "#debtfree", "#calculator"],
        "affinity": {"pinterest": 5, "facebook": 4, "instagram": 4, "twitter": 3},
        "season": None,
        "priority": 5,
    },
    "health-calculators": {
        "label": "Health & Fitness",
        "emoji": "🏃",
        "theme": (239, 68, 68),
        "value": "Track the metric that actually moves your goal.",
        "angles": ["quick self-check", "what the number means", "goal-setting", "myth-busting"],
        "hashtags": ["#fitness", "#health", "#weightloss", "#nutrition", "#fitnessjourney",
                     "#healthylifestyle", "#workout", "#wellness", "#caloriecounting", "#bmi"],
        "affinity": {"pinterest": 5, "instagram": 5, "facebook": 4, "twitter": 2},
        "season": None,
        "priority": 5,
    },
    "everyday-calculators": {
        "label": "Everyday",
        "emoji": "📅",
        "theme": (37, 99, 235),
        "value": "The small calculations you Google every week — solved.",
        "angles": ["did you know", "time-saver", "real-life scenario", "planning hack"],
        "hashtags": ["#lifehacks", "#productivity", "#planning", "#tools", "#timesaver",
                     "#dailyhacks", "#organization", "#howto", "#useful", "#calculator"],
        "affinity": {"pinterest": 4, "facebook": 4, "instagram": 4, "twitter": 3},
        "season": None,
        "priority": 4,
    },
    "math-calculators": {
        "label": "Math",
        "emoji": "🧮",
        "theme": (124, 58, 237),
        "value": "Step-by-step answers, not just a number.",
        "angles": ["worked example", "formula explainer", "homework helper", "common mistake"],
        "hashtags": ["#math", "#mathhelp", "#statistics", "#study", "#studytips",
                     "#mathematics", "#education", "#stem", "#homeworkhelp", "#learnmath"],
        "affinity": {"pinterest": 3, "twitter": 4, "facebook": 3, "instagram": 3},
        "season": None,
        "priority": 4,
    },
    "christmas-calculators": {
        "label": "Christmas",
        "emoji": "🎄",
        "theme": (220, 38, 38),
        "value": "Plan a calmer, cheaper, better-organised holiday.",
        "angles": ["countdown", "holiday budgeting", "planning checklist", "gift math"],
        "hashtags": ["#christmas", "#holidays", "#christmasplanning", "#holidayseason",
                     "#christmascountdown", "#giftideas", "#christmasbudget", "#festive", "#xmas", "#holidayplanning"],
        "affinity": {"pinterest": 5, "instagram": 4, "facebook": 4, "twitter": 2},
        "season": "q4",
        "priority": 4,
    },
    "islamic-calculators": {
        "label": "Islamic",
        "emoji": "🕌",
        "theme": (5, 150, 105),
        "value": "Accurate Islamic dates, Zakat and worship tools.",
        "angles": ["how-to", "date helper", "zakat explainer", "ramadan planning"],
        "hashtags": ["#islam", "#muslim", "#zakat", "#ramadan", "#islamic",
                     "#muslimcommunity", "#deen", "#islamicfinance", "#hijri", "#muslimlife"],
        "affinity": {"facebook": 5, "instagram": 4, "pinterest": 2, "twitter": 3},
        "season": "ramadan",
        "priority": 3,
    },
    "hindu-calculators": {
        "label": "Hindu",
        "emoji": "🪔",
        "theme": (234, 88, 12),
        "value": "Panchang, muhurat and Vedic calculations made simple.",
        "angles": ["muhurat helper", "panchang explainer", "festival date", "vastu tip"],
        "hashtags": ["#hindu", "#hinduism", "#panchang", "#muhurat", "#vastu",
                     "#astrology", "#vedic", "#jyotish", "#festival", "#kundali"],
        "affinity": {"facebook": 5, "instagram": 4, "pinterest": 3, "twitter": 2},
        "season": None,
        "priority": 3,
    },
    "developer-tools": {
        "label": "Developer",
        "emoji": "💻",
        "theme": (15, 23, 42),
        "value": "Ship faster — free dev utilities, no login.",
        "angles": ["dev tip", "before/after", "workflow speed-up", "TIL"],
        "hashtags": ["#webdev", "#programming", "#coding", "#developer", "#javascript",
                     "#100daysofcode", "#devtools", "#code", "#opensource", "#softwareengineering"],
        "affinity": {"twitter": 5, "facebook": 2, "instagram": 2, "pinterest": 1},
        "season": None,
        "priority": 4,
    },
    "generators": {
        "label": "Generators",
        "emoji": "🎲",
        "theme": (217, 70, 239),
        "value": "Pick, spin, randomise — for class, work or game night.",
        "angles": ["use case", "fun fact", "classroom hack", "giveaway helper"],
        "hashtags": ["#randomizer", "#tools", "#giveaway", "#teachers", "#classroom",
                     "#productivity", "#fun", "#namepicker", "#wheelspin", "#freetool"],
        "affinity": {"pinterest": 3, "instagram": 3, "facebook": 4, "twitter": 3},
        "season": None,
        "priority": 3,
    },
    "converters": {
        "label": "Converters",
        "emoji": "🔁",
        "theme": (8, 145, 178),
        "value": "Convert anything to anything, instantly.",
        "angles": ["quick reference", "conversion chart", "did you know", "travel/cooking tip"],
        "hashtags": ["#converter", "#unitconversion", "#tools", "#reference", "#measurement",
                     "#howto", "#useful", "#dailytools", "#conversion", "#calculator"],
        "affinity": {"pinterest": 4, "facebook": 3, "instagram": 3, "twitter": 3},
        "season": None,
        "priority": 3,
    },
    "text-tools": {
        "label": "Text",
        "emoji": "✍️",
        "theme": (147, 51, 234),
        "value": "Count, convert and style text in one click.",
        "angles": ["writer tip", "before/after", "social-caption hack", "productivity"],
        "hashtags": ["#writing", "#contentcreator", "#copywriting", "#blogging", "#tools",
                     "#wordcount", "#writingcommunity", "#socialmedia", "#productivity", "#freetool"],
        "affinity": {"pinterest": 3, "instagram": 4, "twitter": 4, "facebook": 3},
        "season": None,
        "priority": 3,
    },
    "image-tools": {
        "label": "Image",
        "emoji": "🖼️",
        "theme": (236, 72, 153),
        "value": "Compress, convert and resize images — in the browser.",
        "angles": ["before/after", "tip", "use case", "speed-up"],
        "hashtags": ["#design", "#graphicdesign", "#imageediting", "#tools", "#contentcreator",
                     "#webdesign", "#compress", "#freetool", "#designtools", "#productivity"],
        "affinity": {"pinterest": 4, "instagram": 4, "twitter": 3, "facebook": 3},
        "season": None,
        "priority": 3,
    },
    "color-tools": {
        "label": "Color & CSS",
        "emoji": "🎨",
        "theme": (244, 63, 94),
        "value": "Generate CSS and colours visually — copy & paste.",
        "angles": ["dev tip", "design inspo", "before/after", "snippet"],
        "hashtags": ["#css", "#webdesign", "#frontend", "#design", "#webdev",
                     "#uidesign", "#coding", "#colorpalette", "#designtools", "#html"],
        "affinity": {"pinterest": 4, "twitter": 4, "instagram": 3, "facebook": 2},
        "season": None,
        "priority": 3,
    },
    "pdf-tools": {
        "label": "PDF",
        "emoji": "📄",
        "theme": (220, 38, 38),
        "value": "Merge, compress and convert PDFs free — no upload limits.",
        "angles": ["office hack", "use case", "tip", "before/after"],
        "hashtags": ["#pdf", "#productivity", "#officehacks", "#tools", "#worktips",
                     "#documents", "#freetool", "#students", "#remotework", "#lifehacks"],
        "affinity": {"pinterest": 4, "facebook": 4, "instagram": 3, "twitter": 3},
        "season": None,
        "priority": 3,
    },
    "seo-tools": {
        "label": "SEO",
        "emoji": "📈",
        "theme": (5, 150, 105),
        "value": "AI-assisted SEO utilities to ship optimised content faster.",
        "angles": ["SEO tip", "before/after", "workflow", "TIL"],
        "hashtags": ["#seo", "#contentmarketing", "#digitalmarketing", "#bloggingtips", "#marketing",
                     "#seotips", "#searchengineoptimization", "#contentcreator", "#aitools", "#growth"],
        "affinity": {"twitter": 5, "pinterest": 3, "facebook": 3, "instagram": 3},
        "season": None,
        "priority": 4,
    },
}

DEFAULT_META = {
    "label": "Tools",
    "emoji": "🧰",
    "theme": BRAND["primary"],
    "value": "A free, instant online tool from CalcaTools.",
    "angles": ["did you know", "use case", "tip", "worked example"],
    "hashtags": ["#tools", "#calculator", "#freetool", "#productivity", "#online",
                 "#useful", "#dailytools", "#howto", "#lifehacks", "#calcatools"],
    "affinity": {"facebook": 3, "instagram": 3, "pinterest": 3, "twitter": 3},
    "season": None,
    "priority": 2,
}


def meta_for(category_slug: str) -> dict:
    return CATEGORY_META.get(category_slug, DEFAULT_META)
