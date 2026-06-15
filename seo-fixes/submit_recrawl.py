#!/usr/bin/env python3
"""
CalcaTools — GSC recrawl + verification helper (Session 34).

Uses the verified-owner SERVICE ACCOUNT (gsc_service_key.json) — which works
permanently and never hits the OAuth 7-day expiry — to:

  1. (inspect)  URL-Inspect each GSC error URL and print Google's current verdict
                (read quota: 2000/day, separate from the publish quota).
  2. (submit)   Push URL_UPDATED notifications to the Indexing API so Google
                recrawls the now-fixed URLs (publish quota: 200/day, shared with
                the site's autopilot; the script stops cleanly on 429).

Run AFTER deploying class-google-auth.php + calca-s34-redirects.php.

    pip install pyjwt cryptography requests
    python submit_recrawl.py --key /path/to/gsc_service_key.json --inspect
    python submit_recrawl.py --key /path/to/gsc_service_key.json --submit
"""
import argparse
import json
import time

import jwt
import requests

SITE = "https://calcatools.com/"
TOKEN_URI = "https://oauth2.googleapis.com/token"

# URLs that are FIXED at origin and should be recrawled (URL_UPDATED).
RECRAWL = [
    "https://calcatools.com/seo-tools/ai-meta-title-description-generator/",  # 200 now (was stale 404)
    "https://calcatools.com/image-tools/favicon-generator/",                 # redirect target for tag 404
    "https://calcatools.com/pdf-tools/pdf-to-word/",                         # redirect target for FAQ 404
    "https://calcatools.com/math-calculators/half-life-calculator/",         # redirect target
    "https://calcatools.com/christmas-calculators/how-many-days-until-christmas/",  # redirect target
    # The redirecting SOURCE URLs — recrawl so Google re-reads the 301 and clears the error:
    "https://calcatools.com/tag/online-favicon-tool/",
    "https://calcatools.com/how-does-the-pdf-to-word-converter-work/",
    "https://calcatools.com/christmas-calculators/days-until-christmas-calculator/",
    "https://calcatools.com/math-calculators/half-life-in-pharmacology/",
]


def sa_token(key_path, scope):
    d = json.load(open(key_path))
    now = int(time.time())
    payload = {"iss": d["client_email"], "scope": scope, "aud": TOKEN_URI,
               "exp": now + 3600, "iat": now}
    assertion = jwt.encode(payload, d["private_key"], algorithm="RS256")
    r = requests.post(TOKEN_URI, data={
        "grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer",
        "assertion": assertion}, timeout=30)
    r.raise_for_status()
    return r.json()["access_token"]


def inspect(key_path):
    tok = sa_token(key_path, "https://www.googleapis.com/auth/webmasters.readonly")
    h = {"Authorization": "Bearer " + tok, "Content-Type": "application/json"}
    for u in RECRAWL:
        body = {"inspectionUrl": u, "siteUrl": SITE}
        r = requests.post(
            "https://searchconsole.googleapis.com/v1/urlInspection/index:inspect",
            headers=h, json=body, timeout=60)
        if r.status_code != 200:
            print(f"  [{r.status_code}] {u} -> {r.text[:120]}")
            time.sleep(1)
            continue
        res = r.json()["inspectionResult"]["indexStatusResult"]
        print(f"  {res.get('coverageState','?'):<34} fetch={res.get('pageFetchState','?'):<24} {u}")
        time.sleep(1)


def submit(key_path):
    tok = sa_token(key_path, "https://www.googleapis.com/auth/indexing")
    h = {"Authorization": "Bearer " + tok, "Content-Type": "application/json"}
    endpoint = "https://indexing.googleapis.com/v3/urlNotifications:publish"
    sent = 0
    for u in RECRAWL:
        r = requests.post(endpoint, headers=h,
                          json={"url": u, "type": "URL_UPDATED"}, timeout=30)
        if r.status_code == 429:
            print(f"  429 quota exhausted after {sent} — resume next reset (00:00 PT). Remaining start at: {u}")
            break
        print(f"  [{r.status_code}] URL_UPDATED {u}")
        sent += 1
        time.sleep(0.5)
    print(f"submitted {sent}/{len(RECRAWL)}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--key", required=True, help="path to gsc_service_key.json")
    ap.add_argument("--inspect", action="store_true")
    ap.add_argument("--submit", action="store_true")
    a = ap.parse_args()
    if a.inspect:
        inspect(a.key)
    if a.submit:
        submit(a.key)
    if not (a.inspect or a.submit):
        ap.error("pass --inspect and/or --submit")
