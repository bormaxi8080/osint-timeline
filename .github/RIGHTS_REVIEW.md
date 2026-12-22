# Reviewing rights before publication

Run `python3 -I .github/check_rights.py` at the repository root after staging file additions and deletions. CI repeats the check for pull requests and pushes to main. It reads tracked working files without sending them to an external service.

The inventory skips images under `data/composed/` and its subdirectories. These historical collages remain public in Git but are excluded from the Pages artifact. Repository link and image integrity checks still apply. Review any image reused for publication at its new path.

## Cover manager

Run from the repository root with the Python dependencies in `scripts/requirements.txt`. Review the image itself and its terms first. All registry fields are public. Keep personal correspondence, private links and access tokens out of the registry.

```sh
python3 -m tools.covers status
git add data/timelines/img/217.jpg
python3 -m tools.covers review
```

Status lists approved, pending, new, changed, missing and untracked images. Stage additions, edits and renames first. Review prompts for each new, pending or changed tracked cover. Press Enter at the menu to skip. Use `review 217` to select a specific cover, including a historical one. The reviewer defaults to the local Git user name.

Use one of these examples when the same approval applies to every selected image. Ranges are inclusive. Generated work requires a generator or source. For third-party works include the author and a public source. Record modifications and required credits with `--changes`, and preserve any required notices in the publication.

```sh
python3 -m tools.covers approve 217 --own
python3 -m tools.covers approve 217 218 219 --own
python3 -m tools.covers approve 217-230 --own
python3 -m tools.covers approve 217 --generated --source "Generator and version"
python3 -m tools.covers approve 217 --author "Artist" --source "https://example.org/art" --license "CC BY 4.0" --changes "Cropped"
python3 -m tools.covers approve 217 --author "Artist" --source "Artist portfolio" --permission "Author permits publication in Timeline"
```

The CLI updates only the registries, then runs the full rights check. A skipped new file or unrelated problem can still fail that check. Completed decisions remain saved. Review and stage the changes before committing.

```sh
git diff -- .github/rights.json .github/pending-covers.json .github/cover-provenance.json
git add .github/rights.json .github/pending-covers.json .github/cover-provenance.json
python3 -I .github/check_rights.py
```

[Cover provenance](cover-provenance.json) groups dated decisions by SHA-256 so history follows the image across renames. Each path describes the file at review time. The 215 original digests from v1.8.2 have a frozen `legacy` baseline. Their authors, terms and dates were undocumented. Add an explicit decision to supplement a legacy record. Keep the original history. Pending files have no approval until reviewed.

## Numbered issue covers

The checker matches unchanged files first, then recognizes renames and swaps by digest within `data/timelines/img/` for numeric JPG, JPEG, PNG and WebP covers. JPG and JPEG are equivalent. Each reviewed copy can match only once. Extra copies, missing files, new content and moves outside this scope still require review. The checker never rewrites the inventory. When updating it, use the current paths for recognized moves and preserve credits.

If a preloaded cover already in public Git awaits review, record its exact path and digest separately in `.github/pending-covers.json`. The pending list grants no publication permission. A changed or missing pending file fails validation. Both Rights review and the Pages build block a matching issue until the editor checks the source and permissions, records required credits, removes the pending entry and adds the approved digest to `.github/rights.json`. Keep an empty JSON object when no covers are pending. Never commit confidential or unauthorized material.

## Reviewing changes

The initial SHA-256 inventory records existing files. It cannot prove ownership or permission. Review the following before accepting a change.

1. Preserve the author, license text and all required notices. For a new third-party item, record the author, source URL or revision, license or scope of permission, and modifications in the relevant credits or rights document. Keep private correspondence out of Git.
2. Check whether distribution, modification and inclusion in exports are permitted. For a font or archive, inspect the contents and include the required license files in the actual distribution. For a dependency change, review upstream terms and redistribution requirements, including transitive packages. The npm lock check flags missing license labels. Other dependency files are tracked by digest.
3. Use `python3 -I .github/check_rights.py --list` to see current hashes. Update **only reviewed entries** in `.github/rights.json`, explain the evidence in the change description and rerun the check. Add mandatory new notices to REQUIRED in the script.
4. Review the inventory diff separately. Unverified files should stay out of the published tree. The check covers the file types listed in the script. It cannot detect copied prose, embedded data or remotely hosted content.

Routine inventory updates follow the versioning rules for the underlying material.
