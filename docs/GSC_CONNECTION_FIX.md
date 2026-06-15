# AI SEO Plugin — GSC Connection: Root Cause & Fix (Session 34)

## TL;DR

The "GSC keeps disconnecting" problem is a **plugin bug**, not a Google outage.
When the OAuth refresh token dies (it does every ~7 days), the plugin goes fully
dark **even though a working service account is configured right next to it**.
The fix is a ~20-line patch that falls back to the service account. The SA is a
**permanent, verified owner** and was proven working live during this session.

---

## 1. How the plugin authenticates today

`class-google-auth.php` resolves a credential in priority order:

1. OAuth user refresh token — option `calcatools_ai_seo_oauth` or `includes/google_oauth.json`
2. Service account — `includes/gsc_service_key.json`

OAuth tokens cover GSC + Indexing + Analytics in one credential, which is why
S30 switched to OAuth. But there is a latent defect in `get_access_token()`.

## 2. Root cause (proven)

```php
// ORIGINAL — get_access_token()
$o = $this->oauth_creds();
if ( $o ) {
    return $this->oauth_access_token( $o );   // returns FALSE if refresh fails…
}                                             // …and NEVER reaches the SA below
$sa = $this->sa_creds();
if ( $sa ) { return $this->sa_access_token( $sa, … ); }
```

If an OAuth credential **exists** the method returns its result unconditionally.
When the refresh token is expired/revoked, `oauth_access_token()` returns
`false`, and the function returns `false` **without trying the service account**.
Every GSC call (`connection_test`, URL Inspection, bulk-index, autopilot) then
fails with `no_credential` and the UI shows "disconnected".

**Why it recurs weekly:** the OAuth app is almost certainly in **"Testing"**
publishing status in Google Cloud Console. Google **expires refresh tokens for
Testing-status apps after 7 days**. That exactly matches the history — S30
"reconnected OAuth", S31 had to "re-verify", and now S34. Each reconnect lasts
about a week, then the token dies and (because of the bug) takes the whole
integration down with it.

## 3. Evidence the service account is healthy *right now*

Tested live this session from a clean environment with `gsc_service_key.json`:

| Check | Result |
|---|---|
| `autoblogger@…` → `sites.list` | **200**, `https://calcatools.com/` = **siteOwner** |
| `calcatools-gsc@…` → `sites.list` | **200**, `https://calcatools.com/` = **siteOwner** |
| SA token for Indexing API scope | **200** (mints fine) |
| SA → URL Inspection API (`index:inspect`) | **200**, real per-URL verdicts returned |

So the SA path is fully functional **and never expires** — it was self-verified
as an owner in S31 via the Site Verification API. The only reason the plugin
isn't already using it is the early-return bug.

## 4. The fix

Patched file: **`seo-fixes/class-google-auth.php`** (diff: `class-google-auth.patch`).
PHP-lint clean. Three minimal changes:

1. **SA fallback** — `get_access_token()` now tries OAuth, and if the refresh
   fails it parks the dead token in a 15-minute transient and **falls back to
   the service account** instead of returning `false`.
2. **`effective_mode()`** — reports the credential that can *actually* mint a
   token now, so the status UI stops claiming "oauth" while running on the SA.
3. **`connection_test($force=true)`** clears the dead-token + token caches so the
   "Test connection" button can force a fresh OAuth attempt after you re-auth.

```php
// PATCHED — get_access_token()
$o = $this->oauth_creds();
if ( $o && ! get_transient( 'calcatools_gauth_oauth_dead' ) ) {
    $tok = $this->oauth_access_token( $o );
    if ( $tok ) { return $tok; }
    set_transient( 'calcatools_gauth_oauth_dead', 1, 15 * MINUTE_IN_SECONDS );
    calcatools_ai_seo_log( 'OAuth refresh failed; falling back to service account.' );
}
$sa = $this->sa_creds();
if ( $sa ) { return $this->sa_access_token( $sa, implode( ' ', $scopes ) ); }
return false;
```

### Deploy (5 minutes, needs wp-admin/FTP)

1. Confirm `includes/gsc_service_key.json` exists in the plugin dir (the SA key).
   If not, upload `gsc_service_key.json` there — that one file is what makes the
   fallback work.
2. Replace `…/calcatools-ai-seo/includes/class-google-auth.php` with the patched
   version (or apply `class-google-auth.patch`).
3. In **AI SEO Studio → Settings**, click **Test connection**. It should report
   `mode: service_account` + "Connected — property access confirmed."

## 5. Make it permanent (pick one — recommended in order)

1. **Publish the OAuth app to "Production"** in Google Cloud Console →
   *OAuth consent screen* → *Publish app*. This removes the 7-day refresh-token
   expiry entirely, so OAuth stops dying. (Best long-term: keeps OAuth's GA4 +
   per-user scopes while ending the breakage.)
2. **Or rely on the SA as primary** — with this patch the plugin already
   self-heals onto the SA, so even if you do nothing else, GSC/Indexing keep
   working through every future OAuth death. (GA4 read still needs OAuth or the
   SA added to the GA4 property.)
3. Keep the two service-account keys (`autoblogger@…`, `calcatools-gsc@…`) as
   owners in GSC — both are already verified, giving redundancy.

## 6. Residual owner-only items (unchanged from S33)

- GSC UI "Validate fix" buttons require a `calcatools@gmail.com` browser login —
  no API exists for those clicks.
- Optional: raise the Indexing API publish quota (200/day) in Cloud Console
  project `calcatools-seo-engine`.
