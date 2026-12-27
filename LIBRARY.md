# Publishing OSINTech Timeline

[Reader](https://timeline.osintech.dev/) · [Repository checks](scripts/VALIDATION.md) · [Releases](CHANGELOG.md) · [Roadmap](TODO.md)

## Publish an issue

1. Work in `DRAFT.md` and `draft/`. Keep unpublished files outside `data/timelines/`. GitHub itself is public. These files are excluded from the Pages artifact but can be read in Git history.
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
