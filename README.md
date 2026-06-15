# CalcaTools — Session 34 Deliverables

This repo holds the Session-34 work for **calcatools.com**: the AI-SEO-plugin GSC
connection fix, the Google Search Console error remediation, the tools/calculators
analysis, and a working **social-posting automation system** (10 posts/day across
Pinterest, Facebook, Instagram and X).

> The live site is operated out-of-band (WP REST / GSC / Indexing APIs), not from
> this repo. The `seo-fixes/` artifacts are **ready to paste** into wp-admin/FTP;
> `social-automation/` is a runnable system.

## 1. `seo-fixes/` — GSC connection + error fixes

| File | Purpose |
|---|---|
| `class-google-auth.php` | **Patched plugin** — falls back to the service account when the OAuth token dies (the recurring "GSC disconnected" bug). PHP-lint clean. |
| `class-google-auth.patch` | Unified diff vs the deployed source. |
| `calca-s34-redirects.php` | mu-plugin — 301s the 2 genuine 404s to live tools. |
| `submit_recrawl.py` | Service-account recrawl + URL-inspection helper (quota-aware). |

Root cause + deploy steps: **`docs/GSC_CONNECTION_FIX.md`**.
Per-URL error triage (live + Google verdict): **`docs/GSC_ERRORS_REMEDIATION.md`**
and `docs/DELIVERABLE_s34_gsc_error_disposition.csv`.

## 2. `social-automation/` — the engine

10 posts/day across 4 networks from the live 597-tool catalog, with platform-spec
images, SEO captions + hashtags + tracked tool URLs, rotation, seasonal boost, and
safe-by-default dry-run publishing (live when tokens are set). See
`social-automation/README.md`. Verified end-to-end: 30-day plan, 0 same-platform
repeats, deterministic, seasonal boost active in Q4.

Sample rendered cards: `social-automation/out/images/SAMPLE_*.png`.

## 3. `docs/` — analysis & strategy

| Doc | What |
|---|---|
| `TOOLS_CALCULATORS_ANALYSIS.md` | 597-tool inventory, promotion tiers, indexing posture, platform routing, seasonal calendar |
| `SOCIAL_TRAFFIC_STRATEGY.md` | Platform-by-platform growth plan + KPIs + account safety |
| `CONTENT_PLAN_10_PER_DAY.md` | The concrete daily 10, rotation/seasonal proof, real 7-day sample |
| `GSC_CONNECTION_FIX.md` / `GSC_ERRORS_REMEDIATION.md` | the two GSC fixes |
| `DELIVERABLE_s34_tool_catalog.csv` | all 597 tools w/ tier + platform affinity |
| `DELIVERABLE_s34_sample_7day_schedule.csv` | 70-post sample schedule |
| `DELIVERABLE_s34_gsc_error_disposition.csv` | per-URL GSC error disposition |

## What needs the site owner

- **Deploy** `seo-fixes/` (wp-admin/FTP) — this upload didn't include WP
  app-password/FTP, so the patch + redirects are handed off ready to paste.
- **Social go-live**: add platform API tokens to `social-automation/.env`
  (or run dry-run + CSV → Buffer/Publer). Instagram/X need official API access.
- Optional: publish the OAuth app to Production (ends the 7-day token expiry);
  GSC UI "Validate fix" clicks (need `calcatools@gmail.com` login).
