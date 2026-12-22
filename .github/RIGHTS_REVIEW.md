# Reviewing rights before publication

Run `python3 -I .github/check_rights.py` at the repository root after staging file additions and deletions. CI repeats the check for pull requests and pushes to main. It reads tracked working files without sending them to an external service.

The inventory skips images under `data/composed/` and its subdirectories. These historical collages remain public in Git but are excluded from the Pages artifact. Repository link and image integrity checks still apply. Review any image reused for publication at its new path.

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
