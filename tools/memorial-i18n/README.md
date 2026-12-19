# Bilingual memorial — review branch

The English page `docs/memorial.html` is the shared page template. Generate
`docs/ar/memorial.html` using Python 3 with no third-party dependencies:

    python tools/memorial-i18n/generate.py
    python tools/memorial-i18n/generate.py --check

Update the Arabic text and interface dictionaries (TSV) and the scoped RTL
stylesheet here. The original testimonial JSON is the source of record;
translated quotations and display names are in `docs/data/testimonials-ar.json`.
Arabic originals remain in their original words. Arabic translations of English
testimonials have a clearly labelled original-text toggle. Keep publication
titles, technical identifiers, original screenshots, and linked source documents
unchanged.

## Private local preview

Download the feature branch ZIP, extract it, open a terminal in the extracted
directory, and run:

    python -m http.server 8000 --directory docs

Open http://localhost:8000/memorial.html or
http://localhost:8000/ar/memorial.html. No production deployment is required.
If downloading the Actions preview artifact instead, serve its extracted docs
contents directly with `python -m http.server 8000`. The existing cross-project
CV image and sibling-site links may require the deployed community projects.
The submission form is prevented from sending live submissions on preview
hosts. Do not deploy from this branch.

The branch-only Actions workflow checks both languages at desktop and mobile
widths and creates screenshots and a local preview artifact. Browser tests
block all external requests. To run locally, install Playwright and Chromium:

    pip install playwright==1.51.0
    playwright install chromium
    python tools/memorial-i18n/browser_test.py

The Arabic translations and Arabic spellings of names are editorial drafts for
approval before merging. Review the original testimony beside each translation.
