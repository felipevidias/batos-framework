#!/bin/bash

LOG=diagnostic.log

exec > >(tee "$LOG") 2>&1

echo "====================================="
echo "BATOS FRAMEWORK DIAGNOSTIC"
echo "====================================="

date

echo
echo "PWD"
pwd

echo
echo "GIT STATUS"
git status

echo
echo "BRANCH"
git branch

echo
echo "REMOTE"
git remote -v

echo
echo "PYTHON"
python --version

echo
echo "PIP"
pip --version

echo
echo "TREE"
tree -L 2

echo
echo "INSTALLED PACKAGES"
pip list

echo
echo "DEPENDENCY CHECK"
python -m pip check

echo
echo "RUFF"
ruff check .

echo
echo "RUFF FORMAT"
ruff format --check .

echo
echo "PYTEST"
pytest -v

echo
echo "PYTEST COVERAGE"
pytest \
--cov=src/batos \
--cov-report=term-missing \
--cov-report=xml \
--cov-report=html

echo
echo "MYPY"
mypy src

echo
echo "PRE COMMIT"
pre-commit run --all-files

echo
echo "GITIGNORE"
cat .gitignore

echo
echo "TRACKED TIFFS"
git ls-files | grep "\.tif"

echo
echo "IGNORED TIFFS"
git check-ignore tests/data/* tests/reference/*

echo
echo "LARGEST FILES"
find . -type f -exec du -h {} + | sort -hr | head -30

echo
echo "DONE"
