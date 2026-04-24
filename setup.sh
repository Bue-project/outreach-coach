#!/usr/bin/env bash
set -e

cd "$(dirname "$0")"

echo "VAIB Warm Outreach Starter, setup"

if ! command -v py >/dev/null 2>&1 && ! command -v python3 >/dev/null 2>&1; then
  echo "ERROR: Python not found. Install Python 3.10+ first."
  exit 1
fi

PYTHON=$(command -v py || command -v python3)

if ! $PYTHON -c "import typer" >/dev/null 2>&1; then
  echo "Installing typer..."
  $PYTHON -m pip install --user --quiet typer
fi

if ! $PYTHON -c "import instagrapi" >/dev/null 2>&1; then
  echo "Installing instagrapi..."
  $PYTHON -m pip install --user --quiet instagrapi
fi

if ! $PYTHON -c "import playwright" >/dev/null 2>&1; then
  echo "Installing playwright..."
  $PYTHON -m pip install --user --quiet playwright
  $PYTHON -m playwright install chromium
fi

$PYTHON -m outreach.db
echo "SQLite DB ready at ./outreach.db"
echo ""
echo "Done. Open this folder in Claude Code:"
echo "  cd $(pwd) && claude"
echo ""
echo "First time: type /activate (one-time onboarding, about 10 min)"
echo "Then daily: type /outreach"
