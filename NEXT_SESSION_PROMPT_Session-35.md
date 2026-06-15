# CalcaTools — Session 35 Prompt

## Context (end of Session 34, 15 Jun 2026)

Session 34 delivered, in this repo (work handed off as ready-to-deploy artifacts,
since this upload had no WP app-password/FTP):

1. **AI SEO plugin GSC connection — root-caused & patched.** The recurring
   "disconnect" is a code bug: `get_access_token()` never fell back to the
   service account when the OAuth refresh failed (OAuth app is in Testing mode →
   7-day refresh-token expiry). Both service accounts are verified `siteOwner`
   and proven working live (sites.list / Indexing / Inspection all 200). Patch:
   `seo-fixes/class-google-auth.php` (+ `.patch`). **Pending: owner deploys it.**
2. **GSC errors triaged live.** Only 2 genuine 404s (`/tag/online-favicon-tool/`,
   `/how-does-the-pdf-to-word-converter-work/`) → fixed via `calca-s34-redirects.php`.
   The rest are stale crawls already fixed at origin (recrawl via
   `submit_recrawl.py`) or intentional noindex archives. See
   `docs/GSC_ERRORS_REMEDIATION.md` + `DELIVERABLE_s34_gsc_error_disposition.csv`.
3. **Social automation system** (`social-automation/`): 10 posts/day across
   Pinterest/FB/IG/X from the 597-tool catalog, platform-spec images, SEO
   captions+hashtags+tracked URLs, rotation (0 same-platform repeats / 30 days),
   seasonal boost, dry-run-safe publishers + Buffer/Publer CSV export.

## Priorities for Session 35

1. **Confirm the GSC fixes landed:** after the owner deploys `seo-fixes/`, run
   `submit_recrawl.py --inspect` then `--submit`; in 3–7 days re-inspect the 9
   error URLs — expect the 2 genuine 404s to clear (redirect) and the stale ones
   to flip to indexed / "page with redirect". Re-run the full 687-URL audit
   (`inspect_fast.py`) — headline metric: indexed trend 190 → ?
2. **Take the social engine live (or to a scheduler):** collect platform tokens
   into `.env` OR wire the CSV export into Buffer/Publer/Make. Warm up at 5/day
   for 2 weeks, then 10/day. Stand up the link-in-bio hub for Instagram.
3. **Hosting for IG images:** Instagram needs public image URLs — host
   `out/images/` (S3/Cloudflare or `calcatools.com/social-images/`) and set
   `PUBLIC_IMAGE_BASE_URL`.
4. **Attribution:** build the GA4 Social→Tool funnel on the UTM tags; track
   whether social referrals accelerate indexing of the discovered-not-indexed
   long tail.
5. **Optional plugin hardening:** publish the OAuth app to Production to end the
   7-day expiry; add a GA4 read path on the SA.

## Carry-over owner items
- GSC UI "Validate fix" clicks (need `calcatools@gmail.com` login).
- Optional Indexing API quota increase (project `calcatools-seo-engine`).
- StackCP cache purge; 2 dead Gemini keys.

## Key artifacts
- `seo-fixes/` (plugin patch, redirects mu-plugin, recrawl script)
- `social-automation/` (engine) + `out/images/SAMPLE_*.png`
- `docs/*` (analysis, social strategy, content plan, GSC fix/remediation + CSVs)
