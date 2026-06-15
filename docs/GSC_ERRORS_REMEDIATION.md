# Google Search Console — Error Remediation (Session 34)

Source: the five GSC Coverage drilldown exports dated **15 Jun 2026**. Each URL
below was checked **two ways**: live HTTP (Chrome-UA curl) and the **URL
Inspection API** (Google's own current verdict), run live this session via the
service account.

## Headline

Of everything GSC flags, only **2 URLs are genuine page faults** (real 404s that
need a redirect). Everything else is either **already fixed at origin and just
waiting for a recrawl**, or an **intentional/expected exclusion** (noindex
archives, working redirects, canonicalised tracking URL).

> Key insight: GSC verdicts reflect Google's **last crawl date**, not the live
> page. Several URLs were fixed in earlier sessions but were last crawled in May
> / early June, so GSC still shows the stale error until Google recrawls.

---

## A. Genuine 404s — need a 301 (FIX SHIPPED as a mu-plugin)

| URL | Live | Google verdict | Action |
|---|---|---|---|
| `/tag/online-favicon-tool/` | 404 | Not found (404) | 301 → `/image-tools/favicon-generator/` |
| `/how-does-the-pdf-to-word-converter-work/` | 404 | Not found (404) | 301 → `/pdf-tools/pdf-to-word/` |

Both targets verified **HTTP 200 + "Submitted and indexed"** this session.
Redirects implemented in **`seo-fixes/calca-s34-redirects.php`** → drop in
`wp-content/mu-plugins/` (auto-loads, no activation). After deploy, recrawl the
two source URLs with `submit_recrawl.py --submit`.

## B. Already fixed at origin — recrawl only (no page change needed)

| URL | Live | Google verdict (stale) | Why it's fine |
|---|---|---|---|
| `/seo-tools/ai-meta-title-description-generator/` | **200** | Not found (404), crawled 25 May | Page restored in a later session; returns 200. Pure recrawl. |
| `/math-calculators/half-life-in-pharmacology/` | 301 → `/half-life-calculator/` (200) | Not found (404), crawled 21 May | Clean single-hop 301; target indexed. Will resolve to "Page with redirect". |
| `/christmas-calculators/days-until-christmas-calculator/` | 301 → `/how-many-days-until-christmas/` (200) | Redirect error, crawled 5 Jun | Live chain is one clean 301 → 200 (no loop/chain). Stale verdict; recrawl. |

Target pages (`favicon-generator`, `pdf-to-word`, `half-life-calculator`,
`how-many-days-until-christmas`) all return **"Submitted and indexed / SUCCESSFUL"**
in the Inspection API today.

**Action:** `python submit_recrawl.py --key gsc_service_key.json --submit`
(URL_UPDATED for all of section A + B; quota-aware, stops at 429). The script
uses the service account, so it works regardless of OAuth state.

## C. Not errors — no action (expected behaviour)

| GSC bucket | Count | Disposition |
|---|---|---|
| **Excluded by 'noindex' tag** | 71 | `/tag/*` and `/author/*` archives — intentionally noindex. This is correct SEO hygiene, not a defect. *(Optional cleanup below.)* |
| **Page with redirect** | 9 | Working 301s (vastu-direction, army-body-fat, refinance, muhurat tools…). Expected; not an error. |
| **Alternative page with proper canonical tag** | 1 | `/?ref=producthunt` correctly canonicalises to the homepage. Working as intended. |

### Optional hygiene (not required, improves crawl efficiency)

- The 71 noindex archives still consume crawl budget. If you don't use tag
  archives for navigation, set the tag taxonomy to **noindex + not in sitemap**
  and prune empty tags (e.g. the now-404 `online-favicon-tool` tag). This trims
  the long tail of "Excluded by noindex" without harming rankings.
- Empty tag archives that 404 (like `online-favicon-tool`) should be **deleted**
  in wp-admin so the tag stops being linked at all (the redirect in §A is the
  belt-and-braces in the meantime).

---

## Per-URL evidence (captured live this session)

```
coverageState                      pageFetchState     URL
Not found (404)                    NOT_FOUND          /seo-tools/ai-meta-title-description-generator/
Submitted and indexed              SUCCESSFUL         /image-tools/favicon-generator/        (redirect target)
Submitted and indexed              SUCCESSFUL         /pdf-tools/pdf-to-word/                (redirect target)
Submitted and indexed              SUCCESSFUL         /math-calculators/half-life-calculator/(redirect target)
Submitted and indexed              SUCCESSFUL         /christmas-calculators/how-many-days-until-christmas/
Not found (404)                    NOT_FOUND          /tag/online-favicon-tool/              (GENUINE 404 → redirect)
Not found (404)                    NOT_FOUND          /how-does-the-pdf-to-word-converter-work/ (GENUINE 404 → redirect)
Redirect error                     REDIRECT_ERROR     /christmas-calculators/days-until-christmas-calculator/ (stale; clean 301 live)
Not found (404)                    NOT_FOUND          /math-calculators/half-life-in-pharmacology/ (stale; clean 301 live)
```

## Deploy order

1. Deploy `calca-s34-redirects.php` (mu-plugin) → clears the 2 genuine 404s.
2. Deploy `class-google-auth.php` patch → GSC integration self-heals (see
   `GSC_CONNECTION_FIX.md`).
3. Run `submit_recrawl.py --inspect` (sanity), then `--submit` (recrawl).
4. In ~3–7 days re-inspect; the §A/§B URLs should flip to indexed / "page with
   redirect". Use the GSC UI "Validate fix" on the affected groups
   (needs `calcatools@gmail.com` login).
