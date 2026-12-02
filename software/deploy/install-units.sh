#!/usr/bin/env bash
# Install the systemd units for this checkout and start the timer. Used by deploy.sh and the VM setup.
set -euo pipefail
APP="$(cd "$(dirname "$0")/.." && pwd)"
RUN_USER="${RUN_USER:-$(id -un)}"
for f in "$APP"/deploy/systemd/*.service "$APP"/deploy/systemd/*.timer; do
  sed -e "s|__APP__|$APP|g" -e "s|__USER__|$RUN_USER|g" "$f" \
    | sudo tee "/etc/systemd/system/$(basename "$f")" >/dev/null
done
sudo systemctl daemon-reload
sudo systemctl enable --now traveldreamer-redraw.timer
