#!/usr/bin/env bash
set -euo pipefail

REMOTE="zymerag"
BRANCH="main"
PREFIX="zymerag"

echo "Fetching latest from $REMOTE/$BRANCH..."
git fetch "$REMOTE" "$BRANCH"

echo "Merging upstream changes into $PREFIX/ ..."
git subtree merge --prefix "$PREFIX" "$REMOTE/$BRANCH" --squash -m "Merge upstream ZymeRag changes ($BRANCH) into $PREFIX/"

echo "Done. Review and commit the merged changes locally if desired."
