# Repository integrity validation

The validator scans Git-tracked Markdown using a CommonMark parser with tables enabled. It checks relative links, same-repository main-branch URLs, image paths, case sensitivity, path traversal, Markdown heading and explicit HTML anchors, timeline numbering and README coverage. It also reports unreferenced tracked images. External URLs and historical refs are counted but are not fetched.

## Local use

    python -m pip install -r scripts/requirements.txt
    python -m pytest tests/ -q
    python scripts/validate_repository.py
    python scripts/validate_repository.py --scope resources
    python scripts/validate_repository.py --check-images
    python scripts/validate_repository.py --format json
    python scripts/validate_repository.py --strict

New files must be staged or tracked before validation. The validator reads working-tree contents, not staged blob contents. Exit codes: 0 success, 1 integrity errors (or warnings in strict mode), 2 execution/configuration failure.

The default CI run treats warnings as non-blocking, including historical date typos and unused images. Exact baseline exceptions in the root TOML configuration downgrade known errors to warnings and require a reason. Remove stale exceptions when fixed.

Optional image verification uses Pillow for raster formats; SVG and other formats are checked for path existence only. Heading slug handling approximates GitHub rendering; inline link diagnostics point to the containing block's starting line, not necessarily the exact line. Bare external URLs, HTML srcset, GitHub issue/PR URLs and historical ref resolution are outside the current offline scope.

GitHub Actions runs tests and the validator on main pushes, pull requests and manual dispatch. Download the JSON report from the workflow artifacts. External link monitoring is intentionally separate.

The data/composed/ directory is an archive of generated collages; it is excluded only from unused-image warnings, not from link or raster integrity checks.

Push and pull-request runs also verify raster image contents and extensions. Manual runs can opt in using the check_images input. Actions are pinned to full commit SHAs.
