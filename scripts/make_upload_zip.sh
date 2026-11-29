#!/usr/bin/env bash
# Package exactly the committed files (no .venv, data, weights, API key, logs) for upload to GitHub.
# Output: ../project-redline-computer-vision-upload.zip  (next to the repository folder)
# Two variants are written:
#   ...-upload.zip          files only (for "upload files" in the GitHub web UI, or any host)
#   ...-with-history.bundle full git history (restore with: git clone <bundle> project-redline-computer-vision)
set -euo pipefail
cd "$(dirname "$0")/.."
if [ -n "$(git status --porcelain)" ]; then echo "Uncommitted changes; commit first." >&2; exit 1; fi
OUT="../project-redline-computer-vision-upload.zip"
git archive --format=zip --prefix=project-redline-computer-vision/ -o "$OUT" HEAD
git bundle create ../project-redline-computer-vision-with-history.bundle --all
echo "wrote $OUT ($(git ls-files | wc -l) files) and the history bundle"
