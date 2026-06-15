# CalcaTools Social Automation

A self-contained engine that turns the **597 live CalcaTools calculators/tools**
into a steady, platform-correct social feed — **10 posts/day** across
**Pinterest, Facebook, Instagram and X (Twitter)** — with:

- **Platform-spec branded images** (Pillow, no paid API): 2:3 pins, 4:5 / 9:16 IG,
  1.91:1 FB, 16:9 X — sizes exactly per each network's recommended feed asset.
- **SEO-optimised captions** per platform: front-loaded keyword, value prop, a
  rotating content angle, CTA, the **tracked tool URL** (UTM-tagged), and a
  platform-appropriate **hashtag block** (one auto-derived tool tag + curated
  category tags + brand tags).
- **A 10/day scheduler** with audience-fit routing, priority + **seasonal boost**
  (e.g. Christmas tools in Q4), round-robin rotation (every eligible tool airs
  before repeats — ~3 months of fresh content), and optimal posting times.
- **Safe-by-default publishing**: with no tokens it runs **dry-run** and writes
  the exact intended API payload to `out/queue/`. Add tokens to `.env` to flip
  any network **live** (Facebook Graph, Instagram Graph, X API v2, Pinterest v5).
- **Buffer / Publer / Make / n8n export**: `out/schedule.csv` imports anywhere,
  so you can schedule even with zero direct API access.

## Quick start

```bash
cd social-automation
pip install -r requirements.txt

python -m src.cli status                              # catalog + publisher modes
python -m src.cli plan --start 2026-06-16 --days 7    # build a week, render images
python -m src.cli publish --start 2026-06-16 --days 1 # dry-run (or live with .env)
```

Outputs land in `out/`:

| File | What |
|---|---|
| `out/plan_<start>_<days>d.json` | full structured plan (one entry per post) |
| `out/schedule.csv` | import into Buffer/Publer/Make/n8n |
| `out/images/*.png` | rendered, platform-spec cards |
| `out/queue/*.json` | per-post intended API payload (dry-run) or live result |

## Going live

1. `cp .env.example .env` and fill the networks you want.
2. Instagram needs a **public image URL** — host `out/images/` (S3/Cloudflare or
   `calcatools.com/social-images/`) and set `PUBLIC_IMAGE_BASE_URL`.
3. Schedule the cron (posts only past-due items):

```cron
# every 30 min, post anything due today
*/30 * * * * cd /path/social-automation && python -m src.cli publish --days 1 --due >> out/cron.log 2>&1
```

## Tuning

Everything is in `config.yaml` — daily volume, per-platform split, posting times,
image sizes, caption limits, hashtag counts, seasonal share. Per-category tone,
value props, hashtags, theme colour and platform affinity live in
`src/categories.py`. Re-pull the live catalog any time with
`python -m src.cli refresh-catalog`.

## Layout

```
config.yaml            volume, times, image specs, caption limits
data/catalog.json      597-tool snapshot (enriched)
src/
  catalog.py           live WP-REST pull + enrichment + snapshot
  categories.py        per-category meta (tone, hashtags, theme, affinity)
  captions.py          platform SEO caption builder
  hashtags.py          hashtag selection
  images.py            Pillow platform-spec renderer
  scheduler.py         10/day plan, routing, rotation, seasonal boost
  pipeline.py          orchestration
  publishers/          base + facebook/instagram/twitter/pinterest + CSV export
  cli.py               command line
```
