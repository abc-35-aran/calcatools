# CalcaTools — Tools & Calculators Analysis (Session 34)

A traffic-and-promotability analysis of the **597 live tools** (pulled this
session from the WordPress REST API), built to feed the social strategy. Full
per-tool data: `DELIVERABLE_s34_tool_catalog.csv`.

## 1. Inventory (live, 15 Jun 2026)

| Category | Tools | Social value |
|---|---:|---|
| Math Calculators | 288 | Huge long-tail; search-driven, lower social CTR (route to X + a little Pinterest) |
| Everyday Calculators | 62 | **High social value** — relatable, shareable, broad |
| Hindu Calculators | 62 | Community-driven; strong on FB/IG, festival-seasonal |
| Finance Calculators | 41 | **Highest commercial intent**; Pinterest + FB goldmine |
| Islamic Calculators | 38 | Community-driven; FB/IG, Ramadan-seasonal |
| Christmas Calculators | 24 | **Seasonal rocket (Q4)** — Pinterest especially |
| Health & Fitness | 23 | **High social value** — IG/Pinterest native |
| Developer Tools | 15 | X (Twitter) native; 7 are AI-powered |
| Random Generators | 12 | Fun/utility; FB/IG/classroom |
| Converters | 8 | Evergreen reference; Pinterest charts |
| Text Tools | 7 | Creator audience; X/IG |
| Image Tools | 6 | Visual before/after; Pinterest/IG |
| Color & CSS Tools | 5 | Dev/design; X/Pinterest |
| PDF Tools | 4 | Office/student utility; FB/Pinterest |
| SEO Tools | 2 | Marketer audience; X |
| **Total** | **597** | |

**AI-powered tools (9):** Blog Post Outline, Meta Title & Description, Code Bug
Finder, Cron Expression, Git Commit Message, Image Alt-Text, JSON Extractor,
Regex Builder, Excel Formula. These are the strongest **X / LinkedIn / dev-newsletter**
hooks and deserve their own recurring "AI tool of the week" slot.

## 2. Promotion tiers (drives the scheduler's priority)

| Tier | Tools | Definition | Posting weight |
|---|---:|---|---|
| **T1 — high-intent money/health** | 64 | finance + health | Highest — commercial intent, Pinterest/FB save-rate |
| **T1 — high-volume everyday** | 62 | everyday | Highest — broad relatability |
| **T2 — seasonal/community** | 124 | christmas (24) + hindu/islamic (100) | Boosted in-window (Q4, Ramadan, festivals) |
| **T3 — utility/dev** | 59 | dev, seo, color, text, image, pdf, converters, generators | Steady; audience-specific |
| **T4 — long-tail math** | 288 | math | Volume filler; round-robin so all get aired |

## 3. SEO / indexing posture (context from GSC)

- Indexed trend across recent sessions: **55 → 170 → 190**. With 597 tools +
  ~57 articles in the sitemap, a large share is still **"Discovered – currently
  not indexed"** — classic young-site **crawl-budget** limitation, not on-page
  defects (zero canonical/robots/noindex issues site-wide per S33).
- **Why social matters here:** social shares create crawl signals and referral
  traffic that nudge Google to crawl/index the discovered-not-indexed long tail
  faster than waiting on Domain Rating. Every social post links a specific tool
  with a UTM-tagged URL → measurable assist to indexing + first sessions.
- Each post URL carries `utm_source / utm_medium=social / utm_campaign=social_auto`
  so GA4 + GSC can attribute social → tool traffic per platform.

## 4. Platform routing (audience fit, encoded in `src/categories.py`)

| Platform | Best-fit categories | Eligible tools |
|---|---|---:|
| **Pinterest** | finance, health, christmas, everyday, converters, image/pdf | 582 |
| **Facebook** | everyday, finance, hindu, islamic, christmas, generators, pdf | 597 |
| **Instagram** | health, everyday, christmas, finance, image, text | 597 |
| **X (Twitter)** | developer, seo, math, color, text | 597 |

Affinity weights (0–5) bias *how often* a category is routed to each network so,
e.g., Pinterest leans money/health/seasonal while X leans dev/AI/math.

## 5. Seasonal calendar (when to boost which cluster)

| Window | Cluster | Lead time |
|---|---|---|
| **Oct 1 – Dec 26** | 24 Christmas tools | Start Oct 1; Pinterest needs 30–45 days lead |
| **Ramadan (~Feb–Mar)** | Zakat, Tarawih, Quran-completion, moon-sighting, prayer | Start 2 weeks before |
| **Diwali / Navratri / festival dates** | Hindu muhurat, panchang, festival countdowns | Per-festival, 1–2 weeks before |
| **Jan (New Year)** | finance (budget, savings, debt-payoff) + health (BMI, TDEE, water) | Resolution season — highest finance/health save-rate |
| **Apr–Jul (US tax/summer)** | finance (auto-loan, inflation), everyday (square-footage, mulch, gravel — home/yard) | Evergreen with a seasonal bump |

The scheduler auto-reserves ~40% of a platform's daily slots for an in-window
season; outside windows it runs evergreen rotation.

## 6. Top 25 "hero" tools to anchor the calendar

High intent + broad appeal + good save/share potential (promote on rotation +
pin to profile highlights):

Finance — Compound Interest, Auto Loan, Inflation, Refinance, Triple Discount,
Reverse Markup, Day Rate.
Health — TDEE, BMI/Body-Fat, Water Intake, Protein, Target Heart Rate, Pregnancy,
Period.
Everyday — Square Footage, Mulch, Gravel, Time Zone, Birthday Countdown, Speed,
Fuel Tank.
Utility — PDF to Word, Image Compressor, QR Code Generator, Unit Converter,
Word Counter.

## 7. Recommendations

1. **Run the social engine at 10/day** (see `SOCIAL_TRAFFIC_STRATEGY.md` +
   `CONTENT_PLAN_10_PER_DAY.md`) — it cycles all 597 tools in ~3 months with no
   repeats, front-loading T1 + seasonal.
2. **Pinterest is the single biggest lever** for this catalog — finance/health/
   christmas/everyday are exactly Pinterest's high-save verticals and pins keep
   driving traffic for months. Hence 4 of the 10 daily posts go there.
3. **Give the 9 AI tools a weekly X feature** — they're the most "tweetable" and
   pull a dev/marketer audience that converts to repeat use.
4. **Tie social to indexing:** prioritise posting the **discovered-not-indexed**
   tools first (the engine already round-robins everything; you can seed the
   first 2 weeks from the GSC not-indexed list to push crawl signals).
