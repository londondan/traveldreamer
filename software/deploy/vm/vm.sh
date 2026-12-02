#!/usr/bin/env bash
# Manage the Travel Dreamer test VM (Multipass, native ARM64 Ubuntu with systemd).
#
#   deploy/vm/vm.sh create        launch the VM, push the code, run tests, start the timer
#   deploy/vm/vm.sh sync          push the latest code from this checkout into the VM
#   deploy/vm/vm.sh setup         (re)run setup inside the VM: venv, pytest, timer
#   deploy/vm/vm.sh shell         open a shell in the VM
#   deploy/vm/vm.sh status        timer state, runs in the last 24 h, DB and disk
#   deploy/vm/vm.sh logs [N]      last N journal lines for the service (default 50)
#   deploy/vm/vm.sh offline       drill: block outbound HTTPS (simulate Wi-Fi/API loss)
#   deploy/vm/vm.sh online        undo `offline`
#   deploy/vm/vm.sh set-date "2027-03-14 01:59:50"   drill: set the VM clock (DST, stale marker); turns NTP off
#   deploy/vm/vm.sh ntp-on        turn NTP back on
#   deploy/vm/vm.sh reboot        drill: cold boot, then confirm the timer comes back
#   deploy/vm/vm.sh destroy       delete the VM
#
# Install Multipass first:  brew install --cask multipass
# Defaults mimic a Zero-class board: 1 CPU, 512 MB. Override: VM_MEM=1G VM_CPUS=2 deploy/vm/vm.sh create
set -euo pipefail

NAME="${VM_NAME:-traveldreamer}"
CPUS="${VM_CPUS:-1}"
MEM="${VM_MEM:-512M}"
DISK="${VM_DISK:-8G}"
IMAGE="${VM_IMAGE:-24.04}"
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
APP='$HOME/traveldreamer'

need() { command -v multipass >/dev/null || { echo "Multipass not found. Run: brew install --cask multipass" >&2; exit 1; }; }
vmx() { multipass exec "$NAME" -- bash -lc "$1"; }

sync_code() {
  local tmp; tmp="$(mktemp -d)"
  COPYFILE_DISABLE=1 tar -C "$ROOT" \
    --exclude='.venv' --exclude='.env' --exclude='.git' --exclude='data' --exclude='out' \
    --exclude='mocks' --exclude='__pycache__' --exclude='.pytest_cache' --exclude='*.egg-info' \
    -czf "$tmp/src.tgz" .
  multipass transfer "$tmp/src.tgz" "$NAME:/tmp/src.tgz"
  vmx "mkdir -p $APP && tar -xzf /tmp/src.tgz -C $APP && rm /tmp/src.tgz"
  rm -rf "$tmp"
  echo "code synced to $NAME:~/traveldreamer (secrets and data are never copied)"
}

cmd="${1:-help}"; shift || true
case "$cmd" in
  create)
    need
    multipass launch "$IMAGE" --name "$NAME" --cpus "$CPUS" --memory "$MEM" --disk "$DISK" \
      --cloud-init "$HERE/cloud-init.yaml"
    multipass exec "$NAME" -- cloud-init status --wait
    sync_code
    vmx "$APP/deploy/vm/setup-in-vm.sh"
    ;;
  sync)    need; sync_code ;;
  setup)   need; vmx "$APP/deploy/vm/setup-in-vm.sh" ;;
  shell)   need; multipass shell "$NAME" ;;
  status)
    need
    vmx 'date; timedatectl show -p Timezone -p NTPSynchronized --value | paste -sd" "
         systemctl list-timers traveldreamer-redraw.timer --no-pager
         echo "service runs in last 24h: $(journalctl -u traveldreamer-redraw.service --since "24 hours ago" --no-pager | grep -c "Finished\|Deactivated successfully")"
         systemctl is-failed traveldreamer-redraw.service || true
         ls ~/traveldreamer/data 2>/dev/null || echo "(no data dir yet)"
         df -h / | tail -1; free -m | sed -n 2p'
    ;;
  logs)    need; vmx "journalctl -u traveldreamer-redraw.service -n ${1:-50} --no-pager" ;;
  offline) need; vmx 'sudo iptables -I OUTPUT -p tcp --dport 443 -j REJECT && echo "outbound HTTPS blocked"' ;;
  online)  need; vmx 'sudo iptables -D OUTPUT -p tcp --dport 443 -j REJECT && echo "outbound HTTPS restored"' ;;
  set-date)
    need; [ $# -ge 1 ] || { echo 'usage: vm.sh set-date "2027-03-14 01:59:50"' >&2; exit 1; }
    vmx "sudo timedatectl set-ntp false && sudo timedatectl set-time '$1' && date"
    ;;
  ntp-on)  need; vmx 'sudo timedatectl set-ntp true && timedatectl | grep -i "synchronized"' ;;
  reboot)
    need
    multipass restart "$NAME"
    multipass exec "$NAME" -- cloud-init status --wait >/dev/null
    vmx 'systemctl is-enabled traveldreamer-redraw.timer && systemctl is-active traveldreamer-redraw.timer'
    ;;
  destroy) need; multipass delete --purge "$NAME" && echo "VM deleted" ;;
  *) sed -n '2,19p' "$0" ;;
esac
