# Library roadmap

The current release is [v1.14.0 · Advanced Search](CHANGELOG.md#advanced-search). All seven search tasks are complete. Weekly publishing is independent of software releases.

## Completed milestones

- [x] 0.1.0 · Preserve and inventory the archive under data/
- [x] 0.3.0 · Parse historic and structured issues into entries and mentions
- [x] 0.6.0 · Brand, reader, archive modes, calendar and automated Pages build
- [x] 1.0.0 · Full-text search, filters, resource histories and curated collections
- [x] 1.2.0 · Substack mapping and scheduled source health checks
- [x] 1.5.0 · Saved items, exports, feeds, analytics and editorial reports
- [x] 1.5.1 · Navigate the calendar by month, year or swipe. Show eight recent issues and test responsive layouts.
- [x] 1.5.2 · Version CSS and JavaScript URLs to avoid stale browser caches.
- [x] 1.5.3 · Open original sources in new tabs while keeping the mention history visible.
- [x] 1.5.4 · Apply consistent internal and external link behavior to issues and collections.
- [x] 1.6.0 · On-demand search indexes and automated checks against bulk source exports
- [x] 1.6.1 · Check license notices, media and dependency files in CI
- [x] 1.6.2 · Direct correction requests to LinkedIn from the archive, issue template and README
- [x] 1.7.0 · Synchronized light and dark themes and responsive source links
- [x] 1.8.0 · Russian landing page with live totals, calendar access and search
- [x] 1.8.1 · Add the OSINTech Yellow support badge and verify links on the site and in both READMEs
- [x] 1.8.2 · Recognize identical cover renames and swaps. Block publication of issues with pending cover reviews.
- [x] 1.9.0 · Add [cover status, interactive review and batch approvals](.github/RIGHTS_REVIEW.md#cover-manager). Track provenance by digest and validate it in CI and Pages builds.
- [x] 1.9.1 · Align footer controls, share the homepage layout and test both languages in Chromium and WebKit using a pinned Playwright image.
- [x] 1.10.0 · Localize all internal pages, navigation, filters, help and system messages. Preserve language, query parameters and entry anchors. Share saved items and search indexes while keeping original source text.
- [x] 1.11.0 · Publish the bilingual Data Science collection with 83 resources and source filters.

### 1.11.1 · Data quality and publication

- [x] Move the English and Russian library to [timeline.osintech.dev](https://timeline.osintech.dev/). Verify redirects for existing issue and feed links.
- [x] Keep issue IDs stable across RSS, Atom and JSON Feed when the domain or site path changes. Preserve the Atom feed ID.
- [x] Check feed IDs and destination URLs before deployment. Block retired GitHub Pages links in the generated site, including compressed Pagefind fragments.
- [x] Keep resource IDs stable across URL changes and merges. Redirect old cards and preserve saved links and imported backups.
- [x] Preserve entry anchors when lines move or a URL appears twice in one issue. Test old deep links after corrections.
- [x] Strip only known tracking parameters. Test meaningful queries and fragments, GitHub URL variants and unrelated pages on the same domain.
- [x] Turn duplicate candidates into a regular review queue. Record approved merges in `library/aliases.json`, retain original URLs and test that no mentions disappear.

### 1.12.0 · Editorial Intelligence

- [x] Generate the local `reports/editorial.json` report for repeats, possible duplicates, first mentions, collection candidates and Substack checks.
- [x] Add a [local review command](LIBRARY.md#editorial-intelligence) `python -m tools.review_draft` that accepts a draft outside the public repository and produces a clickable local HTML report.
- [x] Match by URL, name and GitHub repository. Flag duplicates within the draft and across issues. Let the editor mark intentional repeats.
- [x] Link to first and most recent mentions, show days since the last appearance and compare descriptions side by side. Test with Magika in issues #47 and #105.
- [x] Suggest categories, additions to curated collections and updates to existing rows. Leave editorial decisions to the author.
- [x] Show link health and offer an optional URL check using the source monitor policy. Keep the rest of the review usable offline.
- [x] Keep confidential drafts outside Git. Never send draft text to Pages or external models. Test that drafts and reports stay out of Git, Pages and CI artifacts.

#### Incoming resource suggestions from issues and pull requests

Use `python -m tools.review_suggestion` from the repository root. The decision log stays on the editor’s machine.

- [x] Count similar public issues and pull requests from the submitter over a stated time window. Show timestamps and the number of distinct repositories.
- [x] Find repeated URLs and near-identical proposals across repositories. Link to representative submissions for comparison.
- [x] Check whether the submitter owns, maintains or promotes the suggested resource. Cite public evidence and mark uncertain affiliations as unconfirmed.
- [x] Check domain reputation against public threat reports. Record sources and dates, and distinguish unknown reputation from a confirmed threat.
- [x] Inspect external links, redirect chains and final destinations for unexpected domains or downloads without executing submitted code or files.
- [x] Flag possible promotional campaigns using submission timing, repeated wording and shared destinations. Show the evidence and assess malware risk separately.
- [x] Maintain a local list of declined sources with the URL, decision date and reason. Flag repeat submissions for reconsideration and keep the list out of Git and Pages.
- [x] Require explicit editorial approval before publishing any suggested resource. Review relevance, source credibility and reproducibility, and record the decision locally.

### 1.13.0 · Resource Intelligence

- [x] Show first and last mention dates, counts and historical descriptions with links to the issue, entry and original URL.
- [x] Show the latest check date, status and earlier availability checks when recorded.
- [x] Highlight description changes, link former names and URLs, and suggest related tools and alternatives.
- [x] Add [reviewed fields](LIBRARY.md#resource-intelligence) for author, organization, official site, documentation, repository, license, supported platforms, interface (CLI, web, API, desktop or browser extension), pricing and open-source status.
- [x] Distinguish inferred metadata from verified facts and link to supporting evidence.
- [x] Label first appearances as **New**, subsequent mentions as **Repeated** and returns after a gap of at least 180 days as **Rediscovered**. Require evidence for **Updated**, **Moved** and **Discontinued**. A failed check means **Unavailable** only.
- [x] Summarize new, repeated, rediscovered and updated resources per issue. Define counting rules so multiple links and overlapping labels do not inflate totals.

### 1.14.0 · Advanced Search

- [x] Support first-mention filtering via URL parameters such as `?first=2024-02`. Test combined filters and shareable search URLs in both languages.
- [x] Add search-box history filters such as `is:new`, `is:repeated`, `mentions:>3`, `first:2024` and `last:2026`.
- [x] Support `org:google`, `platform:linux`, `license:mit`, `has:api`, `has:github` and exclusions such as `-domain:github.com`.
- [x] Add autocomplete, operator hints, spelling suggestions, synonyms, abbreviations, highlighted matches and useful suggestions for empty results.
- [x] Sort by first mention, last mention or mention count. Let readers compare 2–5 resources by features, availability, history, license and platform.
- [x] Add a reviewed English–Russian search glossary. Test “геолокация” against geolocation, GEOINT and geospatial, and “распознавание лиц” against face recognition and facial recognition. Preserve original issue text.
- [x] Measure latency, request counts and transferred bytes for representative desktop and mobile queries. See [measurements](LIBRARY.md#advanced-search).

## Proposed milestones

Next up is **1.15 Personal library**. Readers can already save searches and export bookmarks. The remaining work covers organization, changes since the last visit and notes in exports.

As of v1.14.0, 64 checklist items are complete and 21 remain open. Proposed versions are provisional.

| Milestone | Completed | Open |
| --- | ---: | ---: |
| 1.15 Personal library | 2 | 3 |
| 1.16 Advanced analytics | 2 | 4 |
| 1.17 Discovery | 1 | 3 |
| 2.0 OSINTech Knowledge Graph | 1 | 4 |
| 2.1 Semantic search | 1 | 3 |
| 2.2 OSINTech Research Assistant | 0 | 4 |

### 1.15 · Personal library

- [x] Save issues, entries, resources, collections and queries locally without an account. Share bookmarks across both languages.
- [x] Export personal selections to Obsidian-compatible Markdown and JSON. Test JSON backup restoration and invalid imports.
- [ ] Add folders, tags, notes, search and reading states (to explore, reviewed, in use).
- [ ] Let readers track saved queries and see new matches since their last visit.
- [ ] Include notes in Markdown and JSON exports. Test older backups and merged resources.

### 1.16 · Advanced analytics

- [x] Chart new resources by month. Show annual totals by topic, frequently mentioned resources and domain counts.
- [x] Explain the editorial sample, first-mention grouping and overlapping topics.
- [ ] Chart topic timelines, rising and declining topics, newly featured tools, domain trends and GitHub project coverage.
- [ ] Let readers compare selected periods and years. Generate annual summaries and multi-year statistics for reports such as *State of OSINT*, *The Rise of AI in OSINT* and *Most Frequently Featured Open Source Tools*.
- [ ] Track link decay and resource survival after one, two and three years where observations allow. Separate unchecked, blocked, temporarily unavailable, moved and confirmed discontinued resources.
- [ ] Publish methodology, coverage and denominators alongside charts. Clarify that first mention may postdate launch.

### 1.17 · Discovery

- [ ] Recommend similar and frequently co-mentioned resources with a short explanation. Offer alternatives for unavailable tools.
- [x] Show *This week in history* on both homepages using the latest issue’s ISO week in previous years.
- [ ] Add current resource status to the historical issue highlights.
- [ ] Offer topic-specific RSS/Atom feeds for GEOINT, SOCMINT, AI, GitHub projects, investigations, new tools and research papers. Preserve the publication limits on bulk exports.

### 2.0 · OSINTech Knowledge Graph

- [x] Link entries to resource histories, original issue anchors and curated collections.
- [ ] Model existing links between issues, entries, mentions, resources, domains, topics and curated collections as graph edges.
- [ ] Add reviewed authors, organizations, GitHub repositories, ownership, former names and alternatives. Record source, date, derivation method and review status for every relationship.
- [ ] Provide author and organization pages, related articles and research, topic histories and an interactive neighborhood around a selected resource.
- [ ] Start with static pages and small on-demand indexes. Measure scale and query needs before adopting a graph database or dedicated backend.

### 2.1 · Semantic search

- [ ] Map natural-language questions to existing filters first. Show the interpreted query so readers can correct it.
- [ ] Evaluate semantic retrieval against keyword and synonym search using bilingual questions about first mentions, topic coverage, repeat counts and availability. Measure relevance, latency, download size and cost.
- [x] Provide keyword and filter search without a paid model API.
- [ ] Preserve that option when adding semantic retrieval.

### 2.2 · OSINTech Research Assistant

- [ ] Evaluate hosting, model access, cost and usage limits separately before enabling generated answers.
- [ ] Answer only from retrieved public material. Cite exact issues and entry anchors with dates, distinguish facts from inference and acknowledge insufficient evidence.
- [ ] Let readers save cited materials as a personal research collection.
- [ ] Test citation accuracy, unsupported questions and exclusion of unpublished material. Keep historical publications under human editorial control.

## Constraints across releases

Keep the static GitHub Pages reader and existing publication checks. Do not restore bulk catalog, entry, mention or bookmark dumps under new formats. Preserve issue feeds, citations and personal backups. Keep inferred relationships visibly separate from editor-confirmed ones.
