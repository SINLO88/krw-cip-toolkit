#!/usr/bin/env bash
# One-shot: create a GitHub repo from THIS directory and push.
# Usage:
#   bash setup_and_push.sh                       # public, repo name = current folder name
#   bash setup_and_push.sh --private             # private repo
#   bash setup_and_push.sh --name my-fx-tool     # custom repo name

set -euo pipefail

REPO_NAME="$(basename "$PWD")"
VISIBILITY="public"

while [ "$#" -gt 0 ]; do
  case "$1" in
    --private) VISIBILITY="private"; shift ;;
    --public)  VISIBILITY="public";  shift ;;
    --name)    REPO_NAME="$2"; shift 2 ;;
    -h|--help)
      grep -E "^# " "$0" | sed 's/^# //'
      exit 0
      ;;
    *) echo "Unknown arg: $1"; exit 1 ;;
  esac
done

# 1. gh CLI check
if ! command -v gh >/dev/null 2>&1; then
  echo "ERROR: gh CLI not found."
  echo "  Install: https://cli.github.com/manual/installation"
  echo "  macOS  : brew install gh"
  echo "  Ubuntu : sudo apt install gh"
  echo "  Windows: winget install --id GitHub.cli"
  exit 1
fi

# 2. gh auth check
if ! gh auth status >/dev/null 2>&1; then
  echo "==> Logging into GitHub..."
  gh auth login
fi

# 3. git init if needed
if [ ! -d .git ]; then
  git init -q -b main
fi

git add .
if ! git diff --cached --quiet; then
  git commit -m "Initial commit: krw-cip-toolkit" -q || true
fi

# 4. Create repo + push
echo "==> Creating GitHub repository: $REPO_NAME ($VISIBILITY)"
gh repo create "$REPO_NAME" --"$VISIBILITY" --source=. --push --remote=origin

# 5. Add topics
echo "==> Adding topics..."
gh repo edit --add-topic korean-won,covered-interest-parity,ecos-api,fred-api,krx,time-series,fx,interest-rate-parity || true

URL=$(gh repo view --json url -q .url)
echo
echo "Done: $URL"
