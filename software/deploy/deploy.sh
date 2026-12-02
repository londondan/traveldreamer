#!/usr/bin/env bash
# Pull the latest code on the Pi and restart. On the Pi, from software/: deploy/deploy.sh
# From the laptop: ssh pi 'cd ~/traveldreamer/software && deploy/deploy.sh'
set -euo pipefail
cd "$(dirname "$0")/.."
git pull --ff-only
.venv/bin/pip install -q -e .
deploy/install-units.sh
echo "deployed $(git rev-parse --short HEAD)"
