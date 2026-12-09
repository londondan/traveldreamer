#!/usr/bin/env bash
# Pull the latest code on the Pi, run the full test suite, and only then restart (V1 O1).
# On the Pi, from software/: deploy/deploy.sh
# From the laptop: ssh pi 'cd ~/traveldreamer/software && deploy/deploy.sh'
#
# If the tests fail the checkout goes back to the commit that was running, nothing is restarted, and the
# script exits 1. The hourly timer runs straight from this folder, so leaving broken code in it is not an option.
set -euo pipefail
cd "$(dirname "$0")/.."
VENV="${VENV:-.venv}"

if [ -n "$(git status --porcelain --untracked-files=no)" ]; then
  echo "refusing to deploy: this checkout has local changes (git status)" >&2
  exit 1
fi
OLD="$(git rev-parse HEAD)"
git pull --ff-only
"$VENV/bin/pip" install -q -e ".[dev]"
if ! "$VENV/bin/python" -m pytest -q; then
  echo "tests failed: putting the checkout back to $(git rev-parse --short "$OLD") and not restarting" >&2
  git reset --hard "$OLD"
  "$VENV/bin/pip" install -q -e . || true
  exit 1
fi
deploy/install-units.sh
echo "deployed $(git rev-parse --short HEAD)"
