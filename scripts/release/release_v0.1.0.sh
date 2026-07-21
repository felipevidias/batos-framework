#!/usr/bin/env bash
set -euo pipefail

cd "$(git rev-parse --show-toplevel)"

if [[ -n "$(git status --porcelain)" ]]; then
  echo "Working tree is not clean."
  exit 1
fi

source .venv/bin/activate

python scripts/validate_release.py

if git rev-parse "v0.1.0" >/dev/null 2>&1; then
  echo "Tag v0.1.0 already exists."
  exit 1
fi

git tag -a v0.1.0 \
  -m "BA-TOS Framework v0.1.0: historical pipeline, LS-AUTO and research tooling"

git push origin v0.1.0

echo "Tag v0.1.0 created and pushed."
