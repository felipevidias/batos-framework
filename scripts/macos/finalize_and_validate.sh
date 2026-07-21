#!/usr/bin/env bash
set -euo pipefail

cd "$(git rev-parse --show-toplevel)"

if [[ ! -d .venv ]]; then
  python3 -m venv .venv
fi

source .venv/bin/activate

python -m pip install --upgrade pip setuptools wheel
python -m pip install -e ".[dev]"

python scripts/freeze_dependencies.py \
  --output requirements-lock-macos.txt

python scripts/validate_release.py

echo "Mac finalization completed."
