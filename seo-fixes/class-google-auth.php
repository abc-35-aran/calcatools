<?php
/**
 * Unified Google authentication for CalcaTools AI SEO Studio.
 *
 * Replaces the v1 service-account-only layer (which had zero property access).
 * Resolves a credential in priority order and mints OAuth2 access tokens used
 * by GSC (Search Analytics + URL Inspection), the Indexing API, and GA4:
 *
 *   1. OAuth user refresh token   — option `calcatools_ai_seo_oauth`
 *   2. OAuth user refresh token   — file   includes/google_oauth.json   (FTP-deployable)
 *   3. Service account            — file   includes/gsc_service_key.json (legacy fallback)
 *
 * A user refresh token for the verified GSC owner (calcatools@gmail.com) grants
 * Search Console + Indexing + Analytics in a single credential and never silently
 * loses access the way an unauthorised service account does.
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

class CalcaTools_Google_Auth {

	const OPT_OAUTH   = 'calcatools_ai_seo_oauth';
	const TOKEN_URI   = 'https://oauth2.googleapis.com/token';

	const SCOPE_WEBMASTERS = 'https://www.googleapis.com/auth/webmasters';
	const SCOPE_INDEXING   = 'https://www.googleapis.com/auth/indexing';
	const SCOPE_ANALYTICS  = 'https://www.googleapis.com/auth/analytics.readonly';
	const SCOPE_SITEVERIFY = 'https://www.googleapis.com/auth/siteverification';

	private $oauth_file = '';
	private $sa_file    = '';

	public function __construct() {
		$this->oauth_file = CALCATOOLS_AI_SEO_PATH . 'includes/google_oauth.json';
		$this->sa_file    = CALCATOOLS_AI_SEO_PATH . 'includes/gsc_service_key.json';
	}

	/** @return string one of 'oauth' | 'service_account' | 'none' */
	public function mode() {
		if ( $this->oauth_creds() ) {
			return 'oauth';
		}
		if ( file_exists( $this->sa_file ) ) {
			return 'service_account';
		}
		return 'none';
	}

	/** Resolve OAuth creds from option first, then deployable file. */
	private function oauth_creds() {
		$o = get_option( self::OPT_OAUTH, [] );
		if ( is_array( $o ) && ! empty( $o['refresh_token'] ) && ! empty( $o['client_id'] ) && ! empty( $o['client_secret'] ) ) {
			return $o;
		}
		if ( file_exists( $this->oauth_file ) ) {
			$j = json_decode( (string) file_get_contents( $this->oauth_file ), true );
			if ( is_array( $j ) ) {
				// Accept either flat keys or a {"web":{...}} client wrapper + refresh_token.
				$client = isset( $j['web'] ) ? $j['web'] : $j;
				$creds  = [
					'client_id'     => $client['client_id'] ?? ( $j['client_id'] ?? '' ),
					'client_secret' => $client['client_secret'] ?? ( $j['client_secret'] ?? '' ),
					'refresh_token' => $j['refresh_token'] ?? '',
				];
				if ( $creds['refresh_token'] && $creds['client_id'] && $creds['client_secret'] ) {
					return $creds;
				}
			}
		}
		return null;
	}

	private function sa_creds() {
		if ( ! file_exists( $this->sa_file ) ) {
			return null;
		}
		$j = json_decode( (string) file_get_contents( $this->sa_file ), true );
		return ( is_array( $j ) && ! empty( $j['private_key'] ) ) ? $j : null;
	}

	/** Human-readable label of the active credential. */
	public function account_label() {
		$o = $this->oauth_creds();
		if ( $o ) {
			$saved = get_option( self::OPT_OAUTH, [] );
			return ! empty( $saved['email'] ) ? $saved['email'] : 'OAuth user (' . substr( $o['client_id'], 0, 16 ) . '…)';
		}
		$sa = $this->sa_creds();
		return $sa ? $sa['client_email'] : '—';
	}

	private function base64url( $data ) {
		return rtrim( strtr( base64_encode( $data ), '+/', '-_' ), '=' );
	}

	/**
	 * Get an access token valid for the requested scopes.
	 * OAuth tokens cover all granted scopes at once; SA tokens are minted per-scope.
	 *
	 * FIX (Session 34): when an OAuth credential is configured but its refresh
	 * FAILS (the refresh token expired/was revoked — which happens every 7 days
	 * while the OAuth app is in "Testing" publishing status), we now FALL BACK
	 * to the service account instead of returning false. The service account is
	 * a verified site owner (self-verified in S31) and never expires, so GSC /
	 * Indexing / Inspection keep working through OAuth token death. A short
	 * transient stops us hammering the token endpoint with a known-dead refresh
	 * token on every request.
	 */
	public function get_access_token( $scopes = [ self::SCOPE_WEBMASTERS ] ) {
		$scopes = (array) $scopes;
		$o = $this->oauth_creds();
		if ( $o && ! get_transient( 'calcatools_gauth_oauth_dead' ) ) {
			$tok = $this->oauth_access_token( $o );
			if ( $tok ) {
				return $tok;
			}
			// OAuth present but refresh failed — park it briefly and fall through to SA.
			set_transient( 'calcatools_gauth_oauth_dead', 1, 15 * MINUTE_IN_SECONDS );
			calcatools_ai_seo_log( 'Google Auth: OAuth refresh failed; falling back to service account.' );
		}
		$sa = $this->sa_creds();
		if ( $sa ) {
			return $this->sa_access_token( $sa, implode( ' ', $scopes ) );
		}
		return false;
	}

	/**
	 * Which credential actually served the last/next token — for the status UI
	 * so it stops claiming "oauth" when it is really running on the SA fallback.
	 * @return string 'oauth' | 'service_account' | 'none'
	 */
	public function effective_mode() {
		if ( $this->oauth_creds() && ! get_transient( 'calcatools_gauth_oauth_dead' ) ) {
			// Probe: does OAuth actually mint a token right now?
			if ( $this->oauth_access_token( $this->oauth_creds() ) ) {
				return 'oauth';
			}
			set_transient( 'calcatools_gauth_oauth_dead', 1, 15 * MINUTE_IN_SECONDS );
		}
		return $this->sa_creds() ? 'service_account' : 'none';
	}

	private function oauth_access_token( $creds ) {
		$cache_key = 'calcatools_gauth_oauth_tok';
		$cached    = get_transient( $cache_key );
		if ( $cached ) {
			return $cached;
		}
		$resp = wp_remote_post( self::TOKEN_URI, [
			'timeout' => 30,
			'body'    => [
				'grant_type'    => 'refresh_token',
				'refresh_token' => $creds['refresh_token'],
				'client_id'     => $creds['client_id'],
				'client_secret' => $creds['client_secret'],
			],
		] );
		if ( is_wp_error( $resp ) ) {
			calcatools_ai_seo_log( 'Google Auth (OAuth) error: ' . $resp->get_error_message() );
			return false;
		}
		$body = json_decode( wp_remote_retrieve_body( $resp ), true );
		if ( ! empty( $body['access_token'] ) ) {
			$ttl = isset( $body['expires_in'] ) ? max( 60, (int) $body['expires_in'] - 120 ) : 3300;
			set_transient( $cache_key, $body['access_token'], $ttl );
			return $body['access_token'];
		}
		calcatools_ai_seo_log( 'Google Auth (OAuth) refresh failed: ' . wp_remote_retrieve_body( $resp ) );
		return false;
	}

	private function sa_access_token( $key_data, $scope ) {
		$cache_key = 'calcatools_gauth_sa_' . substr( md5( $scope ), 0, 10 );
		$cached    = get_transient( $cache_key );
		if ( $cached ) {
			return $cached;
		}
		$header  = wp_json_encode( [ 'alg' => 'RS256', 'typ' => 'JWT' ] );
		$now     = time();
		$payload = wp_json_encode( [
			'iss'   => $key_data['client_email'],
			'scope' => $scope,
			'aud'   => self::TOKEN_URI,
			'exp'   => $now + 3600,
			'iat'   => $now,
		] );
		$signing = $this->base64url( $header ) . '.' . $this->base64url( $payload );
		$sig     = '';
		if ( ! openssl_sign( $signing, $sig, $key_data['private_key'], 'sha256WithRSAEncryption' ) ) {
			return false;
		}
		$jwt  = $signing . '.' . $this->base64url( $sig );
		$resp = wp_remote_post( self::TOKEN_URI, [
			'timeout' => 30,
			'body'    => [
				'grant_type' => 'urn:ietf:params:oauth:grant-type:jwt-bearer',
				'assertion'  => $jwt,
			],
		] );
		if ( is_wp_error( $resp ) ) {
			return false;
		}
		$body = json_decode( wp_remote_retrieve_body( $resp ), true );
		if ( ! empty( $body['access_token'] ) ) {
			set_transient( $cache_key, $body['access_token'], 3300 );
			return $body['access_token'];
		}
		return false;
	}

	/**
	 * Authorized JSON request helper. Returns the decoded body array on success,
	 * or a [ 'error' => ... , 'status' => int ] shape on failure.
	 */
	public function request( $method, $url, $body = null, $scopes = [ self::SCOPE_WEBMASTERS ], $timeout = 30 ) {
		$token = $this->get_access_token( $scopes );
		if ( ! $token ) {
			return [ 'error' => 'no_credential', 'status' => 0 ];
		}
		$args = [
			'method'  => strtoupper( $method ),
			'timeout' => $timeout,
			'headers' => [
				'Authorization' => 'Bearer ' . $token,
				'Content-Type'  => 'application/json',
			],
		];
		if ( null !== $body ) {
			$args['body'] = wp_json_encode( $body );
		}
		$resp = wp_remote_request( $url, $args );
		if ( is_wp_error( $resp ) ) {
			return [ 'error' => $resp->get_error_message(), 'status' => 0 ];
		}
		$code = (int) wp_remote_retrieve_response_code( $resp );
		$data = json_decode( wp_remote_retrieve_body( $resp ), true );
		if ( $code >= 400 ) {
			$msg = isset( $data['error']['message'] ) ? $data['error']['message'] : wp_remote_retrieve_body( $resp );
			return [ 'error' => $msg, 'status' => $code, 'raw' => $data ];
		}
		return is_array( $data ) ? $data : [ 'status' => $code, 'raw' => $data ];
	}

	/**
	 * REAL connection test — actually calls the Search Console sites.list endpoint
	 * and confirms the target property is present. No more "file exists => green".
	 *
	 * @return array { connected:bool, message:string, account:string, sites:array, has_property:bool }
	 */
	public function connection_test( $force = false ) {
		$mode = $this->effective_mode();
		$out  = [
			'connected'    => false,
			'mode'         => $mode,
			'account'      => $this->account_label(),
			'sites'        => [],
			'has_property' => false,
			'message'      => '',
		];
		if ( 'none' === $mode ) {
			$out['message'] = 'No Google credential configured.';
			return $out;
		}
		if ( $force ) {
			delete_transient( 'calcatools_gauth_oauth_dead' );
			delete_transient( 'calcatools_gauth_oauth_tok' );
		}

		$res = $this->request( 'GET', 'https://searchconsole.googleapis.com/webmasters/v3/sites', null, [ self::SCOPE_WEBMASTERS ] );
		if ( isset( $res['error'] ) ) {
			$out['message'] = 'API error: ' . $res['error'];
			return $out;
		}
		$entries = isset( $res['siteEntry'] ) && is_array( $res['siteEntry'] ) ? $res['siteEntry'] : [];
		foreach ( $entries as $e ) {
			$out['sites'][] = [
				'url'        => $e['siteUrl'] ?? '',
				'permission' => $e['permissionLevel'] ?? '',
			];
		}
		$host = CalcaTools_AI_SEO_Helpers::home_host();
		foreach ( $out['sites'] as $s ) {
			if ( false !== stripos( $s['url'], (string) $host ) ) {
				$out['has_property'] = true;
				break;
			}
		}
		$out['connected'] = ! empty( $out['sites'] );
		$out['message']   = $out['connected']
			? ( $out['has_property'] ? 'Connected — property access confirmed.' : 'Authenticated, but the calcatools.com property is not in this account.' )
			: 'Authenticated, but this credential has zero property access (sites.list empty).';
		return $out;
	}

	// ------------------------------------------------------- SA self-verify

	/** Mint a service-account access token directly (ignores OAuth priority). */
	public function sa_token( $scope ) {
		$sa = $this->sa_creds();
		return $sa ? $this->sa_access_token( $sa, $scope ) : false;
	}

	/** Authorized JSON request that always uses the service account. */
	private function sa_json_request( $method, $url, $body, $scope ) {
		$token = $this->sa_token( $scope );
		if ( ! $token ) {
			return [ 'error' => 'no_service_account_token', 'status' => 0 ];
		}
		$args = [
			'method'  => strtoupper( $method ),
			'timeout' => 30,
			'headers' => [
				'Authorization' => 'Bearer ' . $token,
				'Content-Type'  => 'application/json',
			],
		];
		if ( null !== $body ) {
			$args['body'] = wp_json_encode( $body );
		}
		$resp = wp_remote_request( $url, $args );
		if ( is_wp_error( $resp ) ) {
			return [ 'error' => $resp->get_error_message(), 'status' => 0 ];
		}
		$code = (int) wp_remote_retrieve_response_code( $resp );
		$data = json_decode( wp_remote_retrieve_body( $resp ), true );
		if ( $code >= 400 ) {
			$msg = isset( $data['error']['message'] ) ? $data['error']['message'] : wp_remote_retrieve_body( $resp );
			return [ 'error' => $msg, 'status' => $code ];
		}
		return is_array( $data ) ? $data : [ 'status' => $code ];
	}

	/**
	 * Bypass for the Search Console "Users and permissions" UI bug: instead of
	 * being *granted* access, the service account *verifies ownership itself*
	 * via the Site Verification API — a FILE token written to the web root
	 * (with a wp_head META fallback) — then registers the property in its own
	 * Search Console account via sites.add. No Search Console UI involved.
	 * Idempotent; safe to re-run any time sites.list goes empty.
	 */
	public function sa_self_verify() {
		$sa = $this->sa_creds();
		if ( ! $sa ) {
			return [ 'ok' => false, 'message' => 'No service-account key file (includes/gsc_service_key.json).' ];
		}
		$site  = home_url( '/' );
		$out   = [ 'ok' => false, 'service_account' => $sa['client_email'], 'site' => $site, 'steps' => [] ];
		$vbase = 'https://www.googleapis.com/siteVerification/v1';

		// 1) FILE token → web root.
		$method = '';
		$tok = $this->sa_json_request( 'POST', $vbase . '/token', [
			'site'               => [ 'identifier' => $site, 'type' => 'SITE' ],
			'verificationMethod' => 'FILE',
		], self::SCOPE_SITEVERIFY );
		if ( empty( $tok['error'] ) && ! empty( $tok['token'] ) ) {
			$file    = ABSPATH . $tok['token'];
			$written = (bool) @file_put_contents( $file, 'google-site-verification: ' . $tok['token'] );
			$out['steps'][] = $written ? 'FILE token written: ' . $tok['token'] : 'FILE token write FAILED (web root not writable)';
			if ( $written ) {
				$method = 'FILE';
			}
		} else {
			$out['steps'][] = 'FILE getToken failed: ' . ( $tok['error'] ?? 'unknown' );
		}

		// 2) META fallback, printed in wp_head by the main plugin file.
		if ( ! $method ) {
			$tok = $this->sa_json_request( 'POST', $vbase . '/token', [
				'site'               => [ 'identifier' => $site, 'type' => 'SITE' ],
				'verificationMethod' => 'META',
			], self::SCOPE_SITEVERIFY );
			if ( empty( $tok['error'] ) && ! empty( $tok['token'] ) ) {
				$raw = (string) $tok['token']; // META tokens arrive as a full <meta …> tag.
				if ( preg_match( '/content=["\']([^"\']+)["\']/', $raw, $m ) ) {
					$raw = $m[1];
				}
				update_option( 'calcatools_sa_verify_meta', $raw, false );
				$out['steps'][] = 'META token saved for wp_head output';
				$method = 'META';
			} else {
				$out['message'] = 'Could not obtain a verification token: ' . ( $tok['error'] ?? 'unknown' );
				return $out;
			}
		}

		// 3) Verify ownership.
		$ins = $this->sa_json_request( 'POST', $vbase . '/webResource?verificationMethod=' . $method, [
			'site' => [ 'identifier' => $site, 'type' => 'SITE' ],
		], self::SCOPE_SITEVERIFY );
		if ( ! empty( $ins['error'] ) ) {
			$out['message'] = 'webResource.insert failed: ' . $ins['error'];
			return $out;
		}
		$out['steps'][] = 'Ownership verified (owners: ' . implode( ', ', (array) ( $ins['owners'] ?? [] ) ) . ')';
		calcatools_ai_seo_log( 'SA self-verify: ownership verified via ' . $method . ' for ' . $sa['client_email'] );

		// 4) Add the property to the SA's own Search Console account.
		$add = $this->sa_json_request( 'PUT', 'https://www.googleapis.com/webmasters/v3/sites/' . rawurlencode( $site ), null, self::SCOPE_WEBMASTERS );
		$out['steps'][] = empty( $add['error'] ) ? 'Property registered via sites.add' : 'sites.add: ' . $add['error'];

		// 5) Confirm.
		$list = $this->sa_json_request( 'GET', 'https://www.googleapis.com/webmasters/v3/sites', null, self::SCOPE_WEBMASTERS );
		$urls = [];
		foreach ( (array) ( $list['siteEntry'] ?? [] ) as $e ) {
			$urls[] = ( $e['siteUrl'] ?? '' ) . ' (' . ( $e['permissionLevel'] ?? '' ) . ')';
		}
		$out['sa_sites'] = $urls;
		$out['ok']       = ! empty( $urls );
		$out['message']  = $out['ok']
			? 'Service account is now a verified owner with Search Console + Indexing API access.'
			: 'Verification ran but sites.list is still empty — check the steps.';
		calcatools_ai_seo_log( 'SA self-verify result: ' . $out['message'] );
		return $out;
	}

	/** Persist a freshly minted OAuth refresh token (used by the settings UI). */
	public static function save_oauth( $client_id, $client_secret, $refresh_token, $email = '' ) {
		update_option( self::OPT_OAUTH, [
			'client_id'     => trim( $client_id ),
			'client_secret' => trim( $client_secret ),
			'refresh_token' => trim( $refresh_token ),
			'email'         => trim( $email ),
			'obtained_at'   => current_time( 'mysql' ),
		], false );
		delete_transient( 'calcatools_gauth_oauth_tok' );
	}
}
