# Memorial testimonials: moderation and maintenance

The memorial page is `docs/memorial.html`. Approved public testimonials are stored in `docs/data/testimonials.json`.

## Deployment status

Public submissions were enabled on December 16, 2026, after the maintainer confirmed receipt of the test email. New submissions use the subject **New memory of Ahmad Traboulsi**. All submissions remain subject to manual review.

## Initial delivery test (completed; retained for future maintenance)

1. Open https://munchy-bytes.github.io/memorial.html?test-memory=1#words after GitHub Pages publishes the changes.
2. Choose **Share a Memory**. Use clearly labeled test details and a contact email you control. Enter a short test message, choose a publication preference and check consent for the test.
3. Confirm the on-page acceptance message and separately confirm receipt of the email with the subject **TEST — Ahmad memorial testimonial**. Check spam if necessary.
4. Only after confirming delivery, edit the `submissionsOpen=false` flag in the memorial submission script to `submissionsOpen=true`, commit and verify the ordinary memorial URL. The test query is a convenience, not an authentication or security boundary. Never treat it as a private preview.
5. Do not publish the test entry. If delivery fails, keep public submissions disabled and consult Web3Forms configuration and troubleshooting.

The form uses the provider's public access key, a honeypot and client-side field validation. The honeypot is not a guarantee against spam. Consider provider-side CAPTCHA and domain restrictions if spam becomes a problem; check plan support and test before enabling them.

## Review workflow

- Review each incoming email privately; verify the submitter's relationship, publication consent, attribution preference and appropriateness. Request clarification or permission for any material edits. Do not add unverified testimonials or automatically publish submissions.
- For anonymous publication, use "Anonymous" as the public name and remove identifying details from relationship, affiliation and quote as necessary with the author's approval.
- Preserve the original language and wording. The submission dialog offers English and Arabic interfaces; the submitted `form_language` describes the interface, not necessarily the testimonial's language. Set the public `language` field from the actual approved text. Arabic (`ar` or `ar-LB`) uses right-to-left card layout, Arabic-friendly typography and localized dates. The renderer uses text nodes and automatic text direction; keep Arabic names, relationship and affiliation in the wording approved by the author.
- Do not copy private email addresses, private profile URLs, consent records, unapproved submissions or personal correspondence into the public repository, issues or pull requests.
- Keep only necessary moderation records in a suitably protected inbox. Delete rejected or unnecessary submissions when no longer needed. Honor requests for correction or withdrawal and explain that previously published material may survive in Git history or third-party copies.
- Append an approved entry to the JSON array using the fields below. Validate JSON before committing, check the rendered memorial page and verify names, attribution and line breaks.

```json
{
  "id": "unique-public-id",
  "name": "Approved public name",
  "relationship": "Former student",
  "affiliation": "",
  "language": "en",
  "date": "2026-12-16",
  "source": "Submitted memory",
  "quote": "The approved testimonial, in the author's own words."
}
```

Use `ar`, `fr`, `en` or another valid language tag; omit a date or affiliation if not approved. Do not use the sample record as a real testimonial. To remove an entry, delete it from the JSON array and commit. Consider Git history exposure separately if personal information was accidentally published.

Provider documentation: https://docs.web3forms.com/how-to-guides/html-and-javascript
