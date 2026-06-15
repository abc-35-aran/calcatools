# CalcaTools — Social Traffic Growth Strategy (Session 34)

Goal: turn the 597-tool catalog into a compounding **referral + indexing** engine
across **Pinterest, Facebook, Instagram, X (Twitter)** with **10 posts/day**, run
by the automation system in `/social-automation`.

## 1. Why these four, and the role each plays

| Platform | Strategic role | Why it fits CalcaTools |
|---|---|---|
| **Pinterest** | **Primary traffic driver** | Pinterest is a *search engine*; pins are evergreen and rank for months. Finance/health/christmas/everyday are its top "save" verticals. Best ROI for a tools site. |
| **Facebook** | **Reach + community** | Groups (parenting, budgeting, faith communities, home-improvement) + broad shareability of everyday/finance/seasonal tools. |
| **Instagram** | **Brand + discovery** | Visual health/everyday/finance cards; Reels of "calculate X in 10s"; carousels of worked examples. |
| **X (Twitter)** | **Dev/marketer authority** | The 9 AI tools + dev/SEO utilities are natively tweetable; fast to publish, good for "TIL/here's a free tool" threads. |

**Distribution of the 10 daily posts:** Pinterest 4 · Facebook 2 · Instagram 2 ·
X 2. Rationale: front-load Pinterest (long-lived, search-driven), keep the others
at a sustainable 2/day so the account never looks spammy.

## 2. Content pillars (rotate so the feed isn't one-note)

Each post is auto-tagged with a **content angle** drawn from its category:

1. **Worked example** — "What's 4/5 as a decimal? 0.8. Here's the tool 👇"
   (also AEO/featured-snippet bait).
2. **Did-you-know / myth-vs-math** — surprising number, curiosity hook.
3. **Money/health self-check** — "Find your TDEE in 10s", "Will this loan cost…".
4. **Planning/seasonal** — countdowns, holiday budgets, festival muhurats.
5. **Tip / time-saver** — "Stop Googling this every week — bookmark it."
6. **AI tool feature** (X-led) — "Free AI regex builder, no login."

The engine cycles angles per tool so the same calculator can be posted multiple
times over months with a different hook each time.

## 3. Per-platform playbook

### Pinterest (4/day) — the workhorse
- **Format:** 2:3 standard pins (1000×1500), keyword-front title ("Compound
  Interest Calculator (Free Online Finance Tool)"), keyword-rich description,
  4 hashtags, link = the tool URL.
- **Boards:** one per category cluster (Finance, Health, Christmas Planning,
  Everyday Math, Home & Garden, Faith & Festivals, Dev & Design). Pin each tool
  to its primary board.
- **Cadence:** Pinterest rewards consistency over bursts — 4 fresh pins/day,
  spread across the day, beats 28 once a week.
- **Lead time:** seed Christmas/seasonal pins **30–45 days early**.

### Facebook (2/day)
- **Format:** 1.91:1 link cards (1200×630), conversational hook + question, 3
  hashtags, tool link.
- **Amplify in Groups:** share value-first into relevant groups (budgeting,
  pregnancy, home improvement, faith communities) — *answer a question, then link
  the tool*, never raw drops.
- **Best times:** ~09:00 and ~19:30 local.

### Instagram (2/day)
- **Format:** 1 feed post (4:5, 1080×1350) + 1 Story (9:16, 1080×1920) by default;
  weekly **Reel** ("calculate X in 10 seconds" screen-capture).
- **Link:** IG kills in-feed links → use a **link-in-bio** hub (Linktree/Stan/own
  page) that lists the day's featured tools; Stories use the link sticker.
- **Hashtags:** 10–15 mixed reach (niche + mid + brand).
- **Carousels:** worked-example carousels (swipe = steps) get the best saves.

### X / Twitter (2/day)
- **Format:** 16:9 cards (1600×900), punchy ≤270-char copy, 2 hashtags, link.
- **Lean into the 9 AI tools + dev/SEO utilities.** Occasional thread: "10 free
  CalcaTools every developer should bookmark 🧵".
- **Best times:** ~10:00 and ~16:00 local.

## 4. Hashtag strategy

- **Structure per post:** 1 auto-derived tool tag (`#CompoundInterest`) + curated
  **category** tags + brand tags (`#calcatools #freetools`).
- **Counts:** Pinterest 4 · X 2 · Facebook 3 · Instagram 10–15 (mix sizes; avoid
  only mega-tags so smaller tags can rank you).
- All banks live in `src/categories.py` → edit without touching code.

## 5. Link tracking & attribution

Every posted URL is UTM-tagged: `utm_source=<platform>&utm_medium=social&
utm_campaign=social_auto`. In GA4, build a **Social → Tool** funnel; in GSC,
watch referral-assisted indexing of the discovered-not-indexed long tail.

## 6. KPIs & targets (first 90 days)

| Metric | How | 30-day | 90-day |
|---|---|---|---|
| Posts shipped | engine | ~300 | ~900 |
| Pinterest outbound clicks | Pinterest Analytics | 300+/mo | 2,000+/mo |
| Social sessions (GA4) | utm_medium=social | 500+/mo | 4,000+/mo |
| Indexed tools | GSC inspect | 190 → 260+ | 400+ |
| Email/repeat (optional) | link-in-bio hub | establish | grow |

## 7. Compliance & account safety

- Stay within platform automation rules: spaced posting (the engine uses
  per-platform time slots, not bursts), unique image + caption per post, real
  value, no follow/like automation.
- Instagram/X live posting needs **official API access** (IG Graph w/ a Business
  account; X Basic tier+). Until those are set up, run the engine in **dry-run +
  CSV export** and push through **Buffer/Publer/Make/n8n** — same content, same
  schedule, zero ToS risk.

## 8. Operating the engine

See `/social-automation/README.md`. Day-to-day:

```bash
python -m src.cli plan --start <today> --days 7      # build + render a week
python -m src.cli publish --days 1 --due             # cron: post what's due
```

Tune volume/times/hashtags in `config.yaml`; tune tone/affinity in
`src/categories.py`; re-pull the catalog with `refresh-catalog` as you add tools.
