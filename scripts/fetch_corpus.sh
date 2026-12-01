#!/usr/bin/env bash
# Fetch the pinned Kubernetes docs benchmark corpus. See docs/corpus.md.
set -euo pipefail

SHA=5cea26e314a6a876863a65456c7599f6480b3a95
REPO=https://github.com/kubernetes/website.git
SUBDIR=content/en/docs
DEST="$(cd "$(dirname "$0")/.." && pwd)/data/raw/k8s-docs"

if [ -d "$DEST/.git" ] && [ "$(git -C "$DEST" rev-parse HEAD 2>/dev/null)" = "$SHA" ] \
   && [ -d "$DEST/$SUBDIR" ] && [ "$(git -C "$DEST" config core.autocrlf)" = "false" ] \
   && [ -z "$(git -C "$DEST" status --porcelain)" ]; then
  echo "k8s-docs already at $SHA"
  exit 0
fi

rm -rf "$DEST"
mkdir -p "$DEST"
cd "$DEST"
git init -q
git remote add origin "$REPO"
git config core.autocrlf false
git sparse-checkout set --cone "$SUBDIR"
git fetch -q --depth 1 --filter=blob:none origin "$SHA"
git checkout -q --force "$SHA"
echo "k8s-docs checked out at $(git rev-parse HEAD)"
