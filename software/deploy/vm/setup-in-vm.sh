#!/usr/bin/env bash
# Runs INSIDE the VM, from ~/traveldreamer: build the venv, run the tests, install and start the timer.
set -euo pipefail
cd "$(dirname "$0")/../.."
[ -d .venv ] || python3 -m venv .venv
.venv/bin/pip install -q --upgrade pip
.venv/bin/pip install -q -e '.[dev]'
.venv/bin/python -m pytest -q
deploy/install-units.sh
echo "--- timer ---"
systemctl list-timers traveldreamer-redraw.timer --no-pager
