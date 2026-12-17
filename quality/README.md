# Community quality checks

[Open the Community quality workflow](https://github.com/munchy-bytes/munchy-bytes.github.io/actions/workflows/community-quality.yml). It runs daily at 06:23 UTC, on relevant pushes to this repository, and on manual request. Updates in the three project repositories are picked up on the next run.

## Reading the report

Open a run and download the community-quality artifact within 30 days. revisions.txt identifies the four repository versions. A failed browser or catalog check requires investigation. Check errors.txt first, then the Actions logs if a step stopped before creating a report.

- review.txt flags dates, incomplete evidence, and sources awaiting manual confirmation. The review intervals are 30 days for the certification catalog, 90 days for discounts and 180 days for writing and education records.
- external.txt groups non-success responses by outcome and includes source labels. Confirm redirects, login walls, rate limits and outages with the provider. Check the final destination before editing a listing. Review 404 and 410 responses first.
- urls.json lists the external destinations extracted from the catalogs and rendered pages. The checker makes one request per unique URL, limits requests by host, and stops on rate limits. It never follows redirects, submits forms, or changes listings.

Keep an expired claim window distinct from the last day to sit an exam. Check official terms before changing an offer. Keep candidate writer records under review until payment and current availability have been confirmed.

## Reproducing a run

Use the checkout layout and commands in the workflow. Python 3.12, Playwright Chromium and axe-core run the offline checks. The browser blocks nonlocal requests. Run python quality/audit.py first and python quality/links.py separately for external HTTP checks.

Nine public page templates are tested at 320, 768 and 1366 pixels. Automated WCAG rules run in light and dark modes at desktop width. Profile Compass uses hash routing, so its route names are excluded from static anchor checks. Include keyboard-only navigation, screen readers, zoom, dialogs, reduced motion and chapter navigation in manual release reviews. Automated results alone cannot establish WCAG conformance.

Keep the root sitemap aligned with canonical URLs. The writer directory remains excluded while its content is in review. Check social preview cards in docs/community/share after changing page titles or branding.
