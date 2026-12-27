# Project changelog

Semantic versions and Git tags apply to the library, tooling and repository structure. Publishing or correcting issues, artwork, editorial tables and drafts requires no release or changelog entry.

## 1.14.0 · 2026-12-27

### Advanced Search

[Published on GitHub Pages](https://timeline.osintech.dev/resources/) in English and [Russian](https://timeline.osintech.dev/ru/resources/). [Release commit](https://github.com/bormaxi8080/osint-timeline/commit/57d692aa4e444cbface707094e5093419acf1aae) · [Build and deployment](https://github.com/bormaxi8080/osint-timeline/actions/runs/52122371184)

- Filter by appearance, mention count, first and last dates, organization, platform, license, API and GitHub. Exclude terms and filters with a leading minus.
- Apply `is:new`, `is:repeated` and `is:rediscovered` to individual appearances. Count mentions and calculate first and last dates across the full resource history.
- Use reviewed profile data for organization, platform, license and API filters. Include direct GitHub links for `has:github`.
- Add English and Russian query hints, completion, typo suggestions, a curated bilingual glossary, match highlighting and recovery actions for empty results.
- Sort resources by history and compare two to five cards across queries. Keep unverified fields explicitly unknown. Reloading the page clears the comparison.
- Record reproducible cold search measurements for desktop Chromium and mobile WebKit in [the library guide](LIBRARY.md#advanced-search).

## 1.13.0 · 2026-12-27

### Resource Intelligence

- Show dated, source-linked facts separately from inferred metadata in English and Russian. Start with 15 reviewed profiles. Keep undocumented fields empty.
- Highlight description changes since the preceding issue, preserve original citations and link former names and addresses. Suggest related resources by type and topic, and link editorial alternatives to their comparisons or sources.
- Mark first mentions, repeats and returns after 180 days. Require evidence for updates, moves and confirmed discontinuations. Keep availability checks separate.
- Add distinct resource totals and counting rules to every issue. Count a verified update once as a subset, even when multiple links or events refer to one card.

## 1.12.0 · 2026-12-27

### Editorial Intelligence

- Review private Markdown drafts offline with `python -m tools.review_draft`. Compare descriptions with the archive, follow first and latest mentions, mark intentional repeats, check link status and review topic or collection suggestions.
- Review incoming GitHub issues and pull requests with `python -m tools.review_suggestion`. Compare dated submissions, repeated destinations, wording and public affiliations. Report incomplete search results explicitly.
- Keep campaign indicators separate from dated domain reputation evidence. Offer bounded, opt-in HEAD checks that validate each redirect and flag domain changes and possible downloads.
- Record declines and approvals outside Git. Require a reason and three editorial checks before exporting an approved URL. Block pending and declined links during draft review and local builds with the same ledger. Keep private files out of CI and Pages.

## 1.11.1 · 2026-12-27

### Data quality

- Preserve resource IDs on reviewed moves. Redirect former cards in both languages after merges, resolve saved items and imported backups, and keep the original URLs in mention histories.
- Preserve existing entry anchors, including repeated links, when lines shift. Use occurrence numbers for new repeats.
- Remove known tracking keys from resource destinations and identity keys. Keep meaningful parameters, fragments and case-sensitive paths.
- Add a local duplicate review queue and explicit move, merge and distinct decisions. Test history retention, old deep links, redirects and saved items in the release checks.

### Site migration

- Move the library to [timeline.osintech.dev](https://timeline.osintech.dev/). Existing GitHub Pages links redirect to the corresponding pages and feeds. Update canonical URLs, sitemaps and crawler directives for the new domain.
- Resolve the Buy Me a Coffee badge from the site root during validation. Test navigation at the domain root and under a project path.

### Feed compatibility

- The domain migration changed issue IDs, so some readers may show older issues as unread. Keep the IDs already published on the new domain to avoid another change. Future moves can update links independently of RSS GUIDs, Atom feed and entry IDs, and JSON Feed item IDs.
- Set RSS GUIDs to `isPermaLink="false"`. Verify that all three feeds agree on issue IDs and point to the current issue pages. Test a change of both domain and path.

### GitHub Actions

- Run `python -m tools.check_legacy_urls` after the Pages build. Fail before artifact upload if the retired project address appears in generated pages, feeds, the sitemap or compressed Pagefind fragments. Report the offending file and line.

## 1.11.0 · 2026-12-23

- Add the Data Science collection with 83 resources in 11 sections, English and Russian descriptions, and filters for direct mentions, examples and editorial recommendations. Preserve the filters when switching languages.

## 1.10.0 · 2026-12-23

- Add Russian versions of all library pages. Keep the current page, filters and entry anchor when switching languages. Share bookmarks, source material and search indexes across languages.

## 1.9.1 · 2026-12-23

- Center the footer language switch and support badge with consistent spacing. Use the same layout, calendar and recent issues on both homepages, with Russian navigation and a working switch back to English.
- Check footer geometry on both pages in Chromium and WebKit. Run the browser suite in a pinned Playwright image with preinstalled system dependencies.

## 1.9.0 · 2026-12-22

- Add cover status, interactive review and batch approvals. Track provenance by image digest and verify it during rights checks and Pages builds. Preserve existing reviews without inferring authorship.

## 1.8.2 · 2026-12-22

- Recognize byte-identical renames and swaps among numbered covers. Check pending cover rights before publishing the matching issue on Pages.

## 1.8.1 · 2026-12-21

- Add the OSINTech Yellow badge to the shared library header and both READMEs. Check the built links before publishing.

## 1.8.0 · 2026-12-19

- Add a Russian library entry point with live issue totals, calendar and search.

## 1.7.0 · 2026-12-19

- Apply synchronized light and dark library themes with responsive source links.

## 1.6.2 · 2026-12-17

- Direct correction requests to LinkedIn from the archive, issue template and project README.

## 1.6.1 · 2026-12-17

- Check license notices, media and dependency files in CI. See the [rights review procedure](.github/RIGHTS_REVIEW.md).

## 1.6.0 · 2026-12-17

- Retire complete catalog and entry JSON, mentions CSV, Markdown and browser bookmark dumps from Pages. Preserve feeds, BibTeX and personal Saved backups.
- Load search postings and references on demand, reading result text directly from public pages. Keep Pagefind for issue and collection search.
- Keep the editorial review report local and check the Pages publication boundary before deployment.

## 1.5.4 · 2026-12-16

- Apply one link policy across the library, including issue text and collection tables. External websites open in new tabs. Links within Timeline stay in the current tab.

## 1.5.3 · 2026-12-16

- Open each Original link in a new tab while keeping the resource and its mention history open.

## 1.5.2 · 2026-12-16

- Version stylesheet and script URLs to prevent stale cached files from disabling calendar navigation after an upgrade.

## 1.5.1 · 2026-12-16

- Navigate the homepage calendar by month, year or swipe, with links to the corresponding archive month and a shortcut back to the latest edition.
- Open subscription links and GitHub Markdown sources in separate tabs, keeping issue line anchors intact.
- Show eight recent issues below the featured issue on the homepage. Check their order and desktop and mobile grid layouts in browser tests.

## 1.5.0 · 2026-12-16

- Add local bookmarks, portable backups, downloads and feeds, publication analytics, change tracking and editorial review artifacts.

## 1.2.0 · 2026-12-16

- Match public Substack posts by issue and date, preserve alternate editions, and add historical and rotating URL checks with distinct health states.

## 1.0.0 · 2026-12-16

- Add Pagefind, structured entry search, filters, permanent resource histories and linked collection tables. Verify the compressed search fragments against the publication manifest.

## 0.6.0 · 2026-12-16

- Build the branded static reader with previous and next issues, original artwork, archive views, calendar and gated GitHub Pages deployments.

## 0.3.0 · 2026-12-16

- Parse legacy and sectioned Markdown, preserve entry anchors and line references, and derive a URL catalog with configurable aliases, types and topics.

## 0.1.0 · 2026-12-16

- Moved the archive under data/ while preserving relative paths between issues, their images and curated resources. Updated references and validator scopes.
- Added a tracked publication inventory, project version and roadmap.
