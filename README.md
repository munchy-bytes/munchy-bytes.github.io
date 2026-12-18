# Munchy Bytes — Open Knowledge & Community Initiatives

Munchy Bytes is an independent community initiative dedicated to open knowledge, accessible learning and professional growth. **[munchy-bytes.github.io](https://github.com/munchy-bytes/munchy-bytes.github.io) is the core repository for Munchy Bytes.** It hosts the [community website](https://munchy-bytes.github.io/), [Ahmad Traboulsi’s memorial](https://munchy-bytes.github.io/memorial.html) and shared website resources.

## Community initiatives

- [FreeDevCertifications](https://munchy-bytes.github.io/FreeDevCertifications/) — free professional credentials and fully funded opportunities, with a [separate directory for discounts](https://munchy-bytes.github.io/FreeDevCertifications/discounts.html).
- [CommunityWriterPrograms](https://munchy-bytes.github.io/CommunityWriterPrograms/) — a **review preview** extending the [original project](https://github.com/malgamves/CommunityWriterPrograms) by Daniel Madalitso Phiri and contributors. Preliminary leads, not approved offers.
- [Profile Compass](https://munchy-bytes.github.io/ProfileCompass/) — a free, interactive guide to building a stronger online professional presence, showcasing skills and improving career readiness for students, graduates and early-career professionals. [Repository](https://github.com/munchy-bytes/ProfileCompass).
- [Tech Blog](https://medium.com/munchy-bytes) — community publication for technical articles, tutorials and knowledge sharing.

In loving memory of Ahmad Traboulsi (1991–2024), co-founder of Munchy Bytes.

## Where to contribute

Use [community issues](https://github.com/munchy-bytes/munchy-bytes.github.io/issues) for new initiatives, the homepage, memorial, shared navigation, accessibility and changes affecting multiple projects. For a shared change, describe the affected sites and link any implementation issues in their repositories.

| Project | Where to report a change |
| --- | --- |
| Free Dev. Certifications | [Certification issues](https://github.com/munchy-bytes/FreeDevCertifications/issues) for free credentials, discounts, the archive and subscriptions. Include the provider’s source and identify the catalog. |
| Community Writer Programs | [Writer program issues](https://github.com/munchy-bytes/CommunityWriterPrograms/issues) for publications, compensation, submission policies and the handbook. |
| Profile Compass | [Profile Compass issues](https://github.com/munchy-bytes/ProfileCompass/issues) for chapters, exercises and resources. |

Each initiative owns its content, contribution rules, releases and scheduled maintenance. The free and discount catalogs have independent reviews. Partial funding belongs in Discounts. Keep offers with unclear coverage pending verification.

Shared browser preferences and analytics live in [docs/community](docs/community). Before changing shared behavior, check the homepage, memorial and affected project pages on desktop and mobile, including keyboard navigation, theme and reduced motion. Record the checks and rollback steps in the community issue.

## Hosting and maintenance

GitHub Pages serves `main` / `docs` at https://munchy-bytes.github.io/. No build step, API, tracking script or paid service is required. For local preview run `python -m http.server 8000 --directory docs` and open http://localhost:8000. The shared memorial images are hosted on the FreeDevCertifications project under the same domain; they will not resolve in a standalone local server unless the project is also served at that path. Links to the project sites are root-relative for GitHub Pages.

Add future brochures as another article in the project grid in docs/index.html. Preserve independent project URLs, the original writer-program attribution and review-preview status until approval, the memorial content, and theme accessibility. The hub does not publish or approve opportunity records; each project maintains its own catalog and workflow.

## Privacy

The site uses the [shared analytics script](docs/community/analytics.js) and stores theme and motion preferences in the browser. Motion follows the operating system’s reduced-motion setting by default; visitors can explicitly choose On or Off from the header. Sharing copies the public URL, with a manual fallback.

### Memorial gallery
The original portrait remains the default. To enable the two additional photographs, place the original WebP images at `docs/assets/ahmad-sharing-knowledge.webp` and `docs/assets/ahmad-outdoors.webp`. The gallery displays three overlapping printed photographs with hover and focus foreground effects, direct enlarged viewing, keyboard navigation and the hub's motion setting. Do not add the excluded classroom/chair photo.
