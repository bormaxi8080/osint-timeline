# Library roadmap

Only software milestones belong here. Weekly publishing is independent.

- [x] 0.1 · Preserve and inventory the archive under data/
- [x] 0.3 · Parse historic and structured issues into entries and mentions
- [x] 0.6 · Brand, reader, archive modes, calendar and automated Pages build
- [x] 1.0 · Full-text search, filters, resource histories and curated collections
- [x] 1.2 · Substack mapping and scheduled source health checks
- [x] 1.5 · Saved items, exports, feeds, analytics and editorial reports
- [x] 1.6 · On-demand search indexes and automated checks against bulk source exports
- [x] 1.7 · Synchronized light and dark themes and responsive source links
- [x] 1.8 · Russian landing page with live totals, calendar access and search

## Proposed milestones

Version numbers indicate a proposed sequence. Prioritize data quality and local draft review, then resource profiles, analytics and the knowledge graph. The three longer-term goals from proposal section 18 are tracked under 1.10, 2.0 and 2.2.

### 1.9 · Data quality

- [ ] Keep resource IDs stable across URL changes and merges. Redirect old cards and preserve saved links and imported backups.
- [ ] Preserve entry anchors when lines move or a URL appears twice in one issue. Test old deep links after corrections.
- [ ] Strip only known tracking parameters. Test meaningful queries and fragments, GitHub URL variants and unrelated pages on the same domain.
- [ ] Turn duplicate candidates into a regular review queue. Record approved merges in `library/aliases.json`, retain original URLs and test that no mentions disappear.

### 1.10 · Editorial Intelligence

Build on the local `reports/editorial.json` report for repeats, possible duplicates, first mentions, collection candidates and Substack checks.

- [ ] Add a local command such as `python -m tools.review_draft` that accepts a draft outside the public repository and produces a clickable local HTML report.
- [ ] Match by URL, name and GitHub repository. Flag duplicates within the draft and across issues. Let the editor mark intentional repeats.
- [ ] Link to first and most recent mentions, show days since the last appearance and compare descriptions side by side. Test with Magika in issues #47 and #105.
- [ ] Suggest categories, additions to curated collections and updates to existing rows. Leave editorial decisions to the author.
- [ ] Show link health and offer an optional URL check using the source monitor policy. Keep the rest of the review usable offline.
- [ ] Keep confidential drafts outside Git. Never send draft text to Pages or external models. Test that drafts and reports stay out of Git, Pages and CI artifacts.

### 1.11 · Resource Intelligence

- [ ] Extend the existing mention history with first and last dates, counts, description changes, earlier names and URLs, related tools and alternatives.
- [ ] Add reviewed fields for author, organization, official site, documentation, repository, license, supported platforms, interface (CLI, web, API, desktop or browser extension), pricing and open-source status.
- [ ] Show the date and outcome of the last availability check. Distinguish inferred metadata from verified facts and link to supporting evidence.
- [ ] Label first appearances as **New**, subsequent mentions as **Repeated** and returns after a documented gap as **Rediscovered**. Require evidence for **Updated**, **Moved** and **Discontinued**. A failed check means **Unavailable** only.
- [ ] Summarize new, repeated, rediscovered and updated resources per issue. Define counting rules so multiple links and overlapping labels do not inflate totals.

### 1.12 · Advanced search

- [ ] Add history filters such as `is:new`, `is:repeated`, `mentions:>3`, `first:2024` and `last:2026`.
- [ ] Support `org:google`, `platform:linux`, `license:mit`, `has:api`, `has:github` and exclusions such as `-domain:github.com`.
- [ ] Add autocomplete, operator hints, spelling suggestions, synonyms, abbreviations, highlighted matches and useful suggestions for empty results.
- [ ] Sort by first mention, last mention or mention count. Let readers compare 2–5 resources by features, availability, history, license and platform.
- [ ] Test combined filters and shared search URLs. Measure latency, request counts and transferred bytes for representative desktop and mobile queries.

### 1.13 · Personal library

- [ ] Extend Saved with folders, tags, notes, search and reading states (to explore, reviewed, in use). Keep storage local without mandatory accounts.
- [ ] Let readers track saved queries and see new matches since their last visit.
- [ ] Export personal selections and notes to Obsidian-compatible Markdown. Test backup round trips, older backups and merged resources.

### 1.14 · Internationalization

- [ ] Extend the Russian landing page to bilingual navigation, search, filters, help, errors and system messages. Preserve language choice and active queries.
- [ ] Add a reviewed English–Russian search glossary. Test “геолокация” against geolocation, GEOINT and geospatial, and “распознавание лиц” against face recognition and facial recognition. Preserve original issue text.

### 1.15 · Advanced analytics

- [ ] Chart topic timelines, rising and declining topics, newly featured tools, most mentioned resources, domain trends and GitHub project coverage.
- [ ] Compare periods and years. Generate annual summaries and multi-year statistics for reports such as *State of OSINT*, *The Rise of AI in OSINT* and *Most Frequently Featured Open Source Tools*.
- [ ] Track link decay and resource survival after one, two and three years where observations allow. Separate unchecked, blocked, temporarily unavailable, moved and confirmed discontinued resources.
- [ ] Publish methodology, coverage and denominators alongside charts. Explain that the archive reflects editorial selection and that first mention may postdate launch.

### 1.16 · Discovery

- [ ] Recommend similar and frequently co-mentioned resources with a short explanation. Offer alternatives for unavailable tools.
- [ ] Add *This Week in OSINT History* with issues from one, two and three years ago and current resource status.
- [ ] Offer topic-specific RSS/Atom feeds for GEOINT, SOCMINT, AI, GitHub projects, investigations, new tools and research papers. Preserve the publication limits on bulk exports.

### 2.0 · OSINTech Knowledge Graph

- [ ] Generate links between issues, entries, mentions, resources, domains, topics and curated collections from existing archive data.
- [ ] Add reviewed authors, organizations, GitHub repositories, ownership, former names and alternatives. Record source, date, derivation method and review status for every relationship.
- [ ] Provide author and organization pages, related articles and research, topic histories and an interactive neighborhood around a selected resource.
- [ ] Start with static pages and small on-demand indexes. Measure scale and query needs before adopting a graph database or dedicated backend.

### 2.1 · Semantic search

- [ ] Map natural-language questions to existing filters first. Show the interpreted query so readers can correct it.
- [ ] Evaluate semantic retrieval against keyword and synonym search using bilingual questions about first mentions, topic coverage, repeat counts and availability. Measure relevance, latency, download size and cost.
- [ ] Keep basic search usable without a paid model API.

### 2.2 · OSINTech Research Assistant

- [ ] Evaluate hosting, model access, cost and usage limits separately before enabling generated answers.
- [ ] Answer only from retrieved public material. Cite exact issues and entry anchors with dates, distinguish facts from inference and acknowledge insufficient evidence.
- [ ] Let readers save cited materials as a personal research collection.
- [ ] Test citation accuracy, unsupported questions and exclusion of unpublished material. Keep historical publications under human editorial control.

## Constraints across releases

Keep the static GitHub Pages reader and existing publication checks. Do not restore bulk catalog, entry, mention or bookmark dumps under new formats. Preserve issue feeds, citations and personal backups. Keep inferred relationships visibly separate from editor-confirmed ones.
