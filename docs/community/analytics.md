# Shared community analytics

All public community pages load `/community/analytics.js?v=1` and `/community/analytics.css?v=1` from the root GitHub Pages site. The redirect-only Profile Compass journey-v2 page intentionally does not track. GA4 measurement ID: `G-KPLMJVE136`. Consent is shared only on the production GitHub Pages host; previous directory opt-outs migrate, previous directory opt-ins are re-requested for the broader scope. The new root-scoped cookie prefix is `mb`.

## GA4 dashboard configuration

- Keep the existing property and data stream ID. Use page paths to filter each project. Optionally register the event-scoped custom dimension `community_project`.
- Disable Enhanced measurement in the web data stream to avoid automatically collected form, site-search, external URL and history-change events. This implementation sends one explicit page_view per document and retains allowlisted certification interaction events. Disable Google signals and ads personalization if enabled at property level; code also disables ads signals.
- Enable email redaction. Analytics events contain sanitized page locations without queries or fragments. Do not register any user-entered form data as event parameters.
- Verify Realtime/DebugView after GitHub Pages deploys: test fresh profile, decline, allow, navigation to each project, and revoke. Existing analytics history is retained; new community-scoped cookies may create new client identifiers. Confirm the public certification visitor-metrics endpoint's report filter if project-only statistics are desired.

Run `node --test tests/community-analytics.test.cjs` for offline consent and event behavior tests.

## Footer reports

The homepage displays the property report for the community host. Project pages require their exact reports key (the repository name), never the property fallback. The memorial has no public counters. Counts are GA4 totalUsers, screenPageViews and distinct known country codes. One person can visit several projects, and the same country may appear in multiple projects. Never sum project user or country counts. The community countries figure must come from one host-wide GA4 countryId report for the full measurement period, counting each valid country code with positive users exactly once. Project totals cannot reconstruct this distinct count. Profile Compass hash navigation does not generate additional page views.

The read-only Apps Script endpoint returns version 2 with a reports object containing community, FreeDevCertifications, CommunityWriterPrograms and ProfileCompass. Per-report fields are visitors, page_views, countries, start_date, first_view, through and updated_at. Each daily refresh preserves the last successful report independently. The legacy endpoint is supported only on the homepage. Never expose credentials or per-user data. Deploy new versions to the existing URL.
