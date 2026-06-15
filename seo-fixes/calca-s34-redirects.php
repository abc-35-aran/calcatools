<?php
/**
 * Plugin Name: CalcaTools S34 404 Redirects
 * Description: 301-redirects the two genuine "Not found (404)" URLs flagged in
 *              Google Search Console (15 Jun 2026) to their closest live tool,
 *              so the crawl errors clear and any residual link equity is kept.
 * Author:      CalcaTools / Session 34
 * Version:     1.0.0
 *
 * Drop this file in wp-content/mu-plugins/ (it auto-loads, no activation).
 * Verified targets (all HTTP 200 on 15 Jun 2026):
 *   /image-tools/favicon-generator/
 *   /pdf-tools/pdf-to-word/
 *
 * NOTE: the other GSC "errors" are NOT real and need no redirect —
 *   - ai-meta-title-description-generator/  already returns 200 (recrawl only)
 *   - half-life-in-pharmacology/            already a clean 301 (recrawl only)
 *   - days-until-christmas-calculator/      already a clean 301 -> how-many-days-until-christmas/
 *   The 71 "noindex" tag/author archives are intentional WordPress exclusions.
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

add_action( 'template_redirect', function () {
	// Map of source path (no trailing slash, lowercased) => destination URL.
	$map = [
		'/tag/online-favicon-tool'              => home_url( '/image-tools/favicon-generator/' ),
		'/how-does-the-pdf-to-word-converter-work' => home_url( '/pdf-tools/pdf-to-word/' ),
	];

	$path = rtrim( strtolower( parse_url( $_SERVER['REQUEST_URI'] ?? '', PHP_URL_PATH ) ?: '' ), '/' );
	if ( '' === $path ) {
		return;
	}
	if ( isset( $map[ $path ] ) ) {
		wp_redirect( $map[ $path ], 301 );
		exit;
	}
}, 0 );
