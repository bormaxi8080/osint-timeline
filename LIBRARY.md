# Publishing OSINTech Timeline

[Reader](https://timeline.osintech.dev/) · [Repository checks](scripts/VALIDATION.md) · [Releases](CHANGELOG.md) · [Roadmap](TODO.md)

## Publish an issue

1. Keep confidential drafts outside Git and run the [local review](#editorial-intelligence). Use `DRAFT.md` and `draft/` only for material safe to share publicly. Git history remains public even when Pages excludes a file.
2. Save the final text as `data/timelines/osintech-timeline_NN_DD.MM.YYYY.md`. Use the next number and the actual publication date. Include a single Markdown cover such as `![](img/NN.jpg)` pointing into `data/timelines/img/`. Preloaded covers stay offline until a matching issue exists. The root template uses a repository-relative preview path. Change it to the issue-relative path when publishing.
3. Add the issue link to the Timelines list in [README](README.md) using `./data/timelines/`. Stage the Markdown, cover and README. Run `python3 -m tools.covers review` and stage the registry changes as described in the [cover manager guide](.github/RIGHTS_REVIEW.md#cover-manager). Commit and push to main. To correct an older issue, change its original file and push.
4. [Repository Integrity](https://github.com/bormaxi8080/osint-timeline/actions/workflows/validate.yml) checks tracked files. [Timeline Library](https://github.com/bormaxi8080/osint-timeline/actions/workflows/pages.yml) rebuilds the archive, search and feeds from scratch, runs the validator, release gate and browser tests, then publishes only `_site/`. Draft-only pushes run integrity checks and skip Pages. Pull requests run tests without publishing. Editorial reports stay local.
5. Verify the issue at `https://timeline.osintech.dev/issues/NN/` using an unpadded number. Search for a distinctive term. The [calendar](https://timeline.osintech.dev/archive/?view=calendar) uses the date in the filename.

## Editorial checks

Follow the [OSINTech editorial policy](https://osintech.dev/#editorial-policy). Check the week against the date in the issue title on GitHub, Substack and LinkedIn. Label each placement in every copy. Use **Sponsored project** for paid space, **Unpaid collaboration** for agreed coverage without a placement fee, **Community spotlight** for independent selections and **My project** for your own work. Name the sponsor, attribute product claims and identify relevant relationships. Omit unused sections. Keep material corrections dated and visible in each copy.

## Ownership and paths

- `data/timelines/` holds original editions and their images. `data/resources/` holds manually curated Markdown tables. `data/img/` and `data/logo.png` illustrate the repository. `data/composed/` retains historical collages. `data/brand/` contains selected public OSINTech identity exports.
- The previous layout remains at [the pre-migration commit](https://github.com/bormaxi8080/osint-timeline/tree/272281c77c211bc7339ad11d8df83b401672157f). GitHub blob links to moved files on main need the `data/` prefix. Prefer permanent reader links for sharing.
- `scripts/` owns repository validation. `tools/` owns inventory, Markdown parsing, projections, feeds, reports, rendering and release checks. `web/` contains Jinja templates and browser assets.
- `library/topics.json` maps topic keys to labels, regular expressions and collection filenames. Add the Markdown file and its README reference together. Inferred topics never edit curated rows. `library/aliases.json` maps a normalized URL to its reviewed canonical URL. `library/overrides.json` accepts objects keyed by canonical URL with `name` and `type` fields. Resource IDs default to a hash of the normalized URL. Reviewed moves keep the original ID. Each mention records an issue, date, original link, description, source line and anchor.
- Substack links in `library/substack.json` take precedence. Number and date must both match the public RSS title for automatic additions. Previously matched links are carried forward by number and date from the last deployment. For issues 14 and 47 the original title dates differ by one day. The links were checked against their contents. Issues 121–123 have both original and archived editions. Put the preferred address first.
- The daily [source monitor](https://github.com/bormaxi8080/osint-timeline/actions/workflows/monitor-links.yml) uses the same release gate. It checks recent and unresolved addresses at most weekly and rotates older entries in 30 groups, with a ten-minute sampling budget. HEAD responses are advisory. It skips URL queries, IP literals and nonstandard ports. No redirects are followed. Only the last 12 dated status records and redirect fingerprints are retained per resource. The 10 December audit seeds matching public URLs. Live history and change comparisons use the previous Pages snapshot when available. A clean offline build uses the historical baseline.

## Resource Intelligence

The bilingual reader builds resource profiles from public mentions and [reviewed facts](library/profiles.json). Use the stable 16-character card ID as the key. Run `python -m pytest tests/test_intelligence.py` and the full checks below after editing. The [Magika card](https://timeline.osintech.dev/resources/f9d32508e24f9cfb/) and [issue 105](https://timeline.osintech.dev/issues/105/) illustrate the overlap between a return and an update.

### Editing profiles

- Set `reviewed` to the review date in YYYY-MM-DD format. Each record in `facts` contains a public `source` URL and a `values` object. Group fields only when the same source supports each value. Omit unknown fields. Provide each field once.
- Use text for `author`, `organization`, `license` and `pricing`. Use full URLs for `site`, `documentation` and `repository`. Supply a boolean for `open_source` and arrays for `platforms` and `interface`. Supported interfaces are CLI, Web, API, Desktop and Browser extension.
- Each `former` record needs a source and a former `name`, `url` or both. For a change of destination, also use the move workflow below. A historical name alone does not establish a move.
- Each `events` record requires a `kind` and a public `source`. Use `Updated` with the number of the `issue` where the change was observed. Check the release against the issue date. For `Moved` or `Discontinued`, omit the issue number if the evidence applies to the card generally. An HTTP failure never closes a project. A change of wording alone never establishes an update.
- For an editorial alternative, add a record to `alternatives` with a target `id` and an evidence URL in `source`. Existing editorial comparisons also provide alternatives in both directions. Related cards share a type and topic. Rank by shared topics, then distinct issue count, then stable ID. Exclude unavailable or discontinued suggestions.
- Inferred types and repository links point back to the archived mention. Original wording stays visible. Changes compare each description with the first citation in the preceding distinct issue. Additions and deletions are escaped as text.

### Counting resources

Group all links by stable resource ID within each issue. Count one first appearance as **New**. Later appearances are **Repeated** for gaps under 180 calendar days and **Rediscovered** for gaps of 180 days or more. These three counts sum to the distinct issue total. **Updated** counts a subset of those cards once per issue, regardless of how many sources confirm the update. The first appearance refers only to this archive. A zero for updates means none have been verified for that issue.

## Editorial Intelligence

Run the commands from the project root in the Python environment described below. Store drafts and reports outside any Git checkout. The default private directory is `~/.local/share/osintech-review`. To keep a separate ledger, set `OSINTECH_REVIEW_HOME` for **both** review commands and the local build. The optional `--workspace` argument overrides the directory for one command only. Use a private directory on a local disk.

### Review a draft

```sh
python -m tools.review_draft ~/Documents/private/next.md
```

Open the printed file URL. The Russian HTML report shows matching lines, the first and latest issue anchors, elapsed days, side-by-side descriptions, cached link status and suggested collection edits. A name or repository match is a lead for manual review. An exact canonical URL is stronger evidence. Links with different meaningful queries or fragments keep separate identities. Review categories manually.

Run the same command with `--intentional TOKEN` or `--undo TOKEN` using a token from the report. Marks are scoped to the draft path. The report is replaced on the next review of that draft. Review is offline unless you add `--check-links`, which discloses eligible URLs to their hosts through HEAD requests. It skips queries, credentials, IP literals, private addresses and nonstandard ports. Neither tool sends text to a model.

### Review a public suggestion

Set `REF` to a public GitHub issue or PR URL and `URL` to the exact proposed address in the title or body. Quote both when invoking the command.

```sh
python -m tools.review_suggestion inspect "$REF" "$URL" --days 90
python -m tools.review_suggestion show "$REF" "$URL"
```

Inspection fetches public GitHub metadata and the [HaGeZi TIF Mini](https://github.com/hagezi/dns-blocklists) domain list using system curl. No GitHub token is needed. Public search covers up to 1,000 results in the selected window (1–365 days), excluding the original submission. A shared normalized link or at least 82% wording similarity after URL removal qualifies. Matches in two other repositories within seven days of the submission flag possible promotion. Shared boilerplate can inflate counts. See the linked evidence before drawing conclusions.

The report separates ownership, promotion, redirects and threat evidence. A list hit warrants investigation. An unknown domain has no verdict. Supply dated public evidence during inspection with repeatable `--evidence KIND YYYY-MM-DD URL`, where KIND is `owner`, `maintainer`, `promotion` or `confirmed-threat`. Reserve the last label for a confirmed public threat report. Add `--inspect-links` only when appropriate. It contacts up to ten submitted URLs, including the selected URL first, and checks up to six HEAD requests per chain. Every hop uses the source monitor restrictions. No response body is saved or executed.

Inspection records a pending decision. Reinspection requires a fresh decision and retains earlier reasons. Use `show` to reopen the local snapshot offline. Choose one decision after review.

```sh
python -m tools.review_suggestion decline "$REF" "$URL" --reason "Outside the collection scope"
python -m tools.review_suggestion approve "$REF" "$URL" --relevant --credible --reproducible --reason "Verified the documented example and source"
python -m tools.review_suggestion export "$REF" "$URL"
```

Export prints only the approved address. Publication remains manual. The private `decisions.json` retains URLs, dates, sources, reasons and checks. Run draft review and `npm run build` with that ledger before pushing. Both block pending or declined entries known to the ledger. GitHub Actions cannot enforce local decisions on other machines and never reads the ledger. The public site does not receive private reports, submission snapshots or review notes.

## Data quality review

Run `python -m tools.duplicates list` before publishing or inspect `duplicate_queue` in the local `reports/editorial.json` after building. Each pair includes card IDs, URLs, mention counts and the most recent issue. Candidates share a host and path after allowing for HTTP/HTTPS, www and trailing slash differences. Queries and fragments must match after known tracking parameters are removed. Similarity alone never authorizes a merge.

Use the IDs shown by the command. Review each decision in Git before publishing.

- `python -m tools.duplicates distinct ID_A ID_B` dismisses one pair in `library/distinct.json`.
- `python -m tools.duplicates merge OLD_ID KEEP_ID` records a reviewed alias in `library/aliases.json`. The destination keeps its ID. Both language versions redirect the retired card and resolve older bookmarks.
- `python -m tools.duplicates move ID NEW_URL` changes the destination of one card. Quote the URL in your shell. The command records the alias and pins the existing ID in `library/resource_ids.json`. Use merge if the destination already has a card.

Keep the original issue links for citation history. Rebuild and check both card paths, mention histories and the local queue. Keep published suffixes in `library/entry_anchors.json` unchanged. New repeated links use occurrence order within an issue, so moving lines around them is safe. Check the anchors manually when reordering or removing identical occurrences.

## Public data

Keep the feed IDs published after the move to timeline.osintech.dev. Changing them again can cause readers to redisplay old issues. RSS GUIDs, Atom IDs and JSON Feed IDs are permanent, including the trailing slash. When moving the site, update the public URLs and leave `ATOM_FEED_ID` and `issue_feed_id()` in `tools/exports.py` unchanged.

A local build writes `reports/editorial.json` for duplicate review, first mentions, collection candidates and Substack checks. Keep it out of Git, Pages and workflow artifacts. Actions skips this report. Only issue feeds and citations are offered for download. Saved exports contain the visitor's own selections.

Search and Resources use numeric filters, word positions and small reference blocks in `lookup/`. The browser fetches the relevant blocks and reads excerpts from visible results' public pages. Pagefind handles whole issues and collections. The gate checks the file list, reference blocks and index structure before publishing. Do not restore the bulk exports even under other names.

This reduces one-click copying. Public Markdown, build code, indexes and reader pages remain accessible. Hashes route lookups and do not provide secrecy. Earlier copies can still exist. Keep confidential information outside this public project.

## Language and navigation

Each page has an English URL and a Russian counterpart under `/ru/`. Both versions use the same original issue text, resources, downloads, search indexes and saved items. The language switch keeps the page, query and fragment. The browser remembers the selected language for visits to the site root. Direct links to specific sections keep their explicit language.

Use `root` for localized page links, `site` for shared assets and downloads, and `tr()` with `web/ru.json` for interface labels. The source of collection headings and introductions remains the curated Markdown. Update matching translations when that text changes. Only English source documents enter Pagefind to avoid duplicate results.

## Local checks and recovery

Use Python 3.12 and Node 22 at the repository root. Run these commands in an activated virtual environment.

```sh
python -m pip install -r scripts/requirements.txt
npm ci --ignore-scripts
npx playwright install chromium webkit
python -m pytest -q
python scripts/validate_repository.py --check-images
python -m tools.inventory
npm run build
python -m tools.check_legacy_urls
python -m tools.verify
npm test
```

The browser tests serve the generated tree under its actual project prefix on loopback. The release gate validates local links, fragments, covers, compressed Pagefind fragments, search indexes and feeds. Generated output, downloaded metadata and editorial reports are ignored by Git.

If a build fails, the last successful deployment remains available. Fix the reported inputs and push or run Timeline Library manually. For a software regression, restore the affected tooling from the last working tag in a new commit, preserving newer issues and drafts. Keep GitHub Pages configured for GitHub Actions.

Only software changes update `VERSION`, [CHANGELOG](CHANGELOG.md) and a matching `vMAJOR.MINOR.PATCH` tag. Archive edits, issue corrections, cover uploads and draft work do not increment the version.

### Tool comparisons

The [comparison index](https://timeline.osintech.dev/compare/) links paired records to their latest issue mentions. Edit both language variants in `tools/comparisons.py`. Each pair uses stable resource IDs. If either source leaves the archive, the build omits the pair and its links. Verify both languages with the normal site build and `python -m tools.verify`.

### Advanced search

Search and Resources share the same query syntax. Resource filters and sorting open Resources, preserving language and filters. Try `org:google has:api first:2024 last:2025`, `platform:linux`, `license:mit`, `has:github`, `mentions:>3` or `-domain:github.com`. Counts accept =, <, <=, > and >=. First and last dates accept a year, month or full ISO date. Counts and endpoints cover all citations, even when only one matches. Sort by earliest first mention, latest last mention or most citations.

`is:new`, `is:repeated` and `is:rediscovered` match the appearance in an issue under the 1.13 rules. Combine with a year or issue number to narrow the period. Each card appears once per query. Profile filters use verified facts. GitHub includes direct github.com citations. Missing evidence leaves the corresponding comparison field unknown. Select two to five cards across queries on the same page. Reloading clears the selection.

Edit the reviewed groups in `web/assets/search.js` together with bilingual browser tests. For example, геолокация expands to geolocation, GEOINT and geospatial. Распознавание лиц includes face recognition and facial recognition. These are discovery aids. Quote a phrase to bypass expansion. Original issues remain unchanged.

Run `SEARCH_BENCH=1 npm test` after building. The table gives medians of three fresh contexts per query on the local uncompressed server, from navigation to the first page of previews. Counts include assets and documents. Bytes exclude headers. WebKit simulates a 390 px mobile viewport without network or CPU throttling. Results are local baselines, not production timings.

| Query | Chromium 1320 px (ms) | WebKit 390 px (ms) | Requests (both) | Body bytes (both) |
| --- | ---: | ---: | ---: | ---: |
| org:google has:api | 71 | 122 | 12 | 270110 |
| геолокация | 82 | 122 | 39 | 465925 |
| is:repeated | 82 | 124 | 34 | 332081 |
