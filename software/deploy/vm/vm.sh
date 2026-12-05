#!/usr/bin/env bash
# Manage the Travel Dreamer test VM (Multipass, native ARM64 Ubuntu with systemd).
#
#   deploy/vm/vm.sh create        launch the VM, push the code, run tests, start the timer
#   deploy/vm/vm.sh sync          push the latest code from this checkout into the VM
#   deploy/vm/vm.sh setup         (re)run setup inside the VM: venv, pytest, timer
#   deploy/vm/vm.sh shell         open a shell in the VM
#   deploy/vm/vm.sh status        timer state, runs in the last 24 h, DB and disk
#   deploy/vm/vm.sh logs [N]      last N journal lines for the service (default 50)
#   deploy/vm/vm.sh offline       drill: block outbound HTTPS and fail fixture fetches (Wi-Fi/API loss)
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
CMD_LIMIT="${CMD_LIMIT:-120}"        # seconds a drill command may take inside the VM
. "$HERE/lib.sh"

need() { command -v multipass >/dev/null || { echo "Multipass not found. Run: brew install --cask multipass" >&2; exit 1; }; }
vmx() { vm_exec "$NAME" -- bash -lc "$1"; }
vmq() { vm_exec_limit "$CMD_LIMIT" "$NAME" -- bash -lc "$1"; }    # vmx with a time limit

boot_id() { vm_exec_limit "${PROBE_LIMIT:-20}" "$NAME" -- cat /proc/sys/kernel/random/boot_id 2>/dev/null; }
boot_state() { vm_exec_limit "${PROBE_LIMIT:-20}" "$NAME" -- systemctl is-system-running 2>/dev/null; }

# Restart and wait until a NEW boot has finished starting. `multipass restart` can return while
# the old system is still shutting down, so an SSH reply alone proves nothing. Each probe is short
# and retried, because the SSH link can drop while the VM boots.
restart_and_wait() {
  local old new state deadline timeout="${BOOT_TIMEOUT:-300}"
  old="$(boot_id)" || { echo "cannot reach the VM before the restart" >&2; return 1; }
  echo "restarting the VM..." >&2
  limit "$timeout" multipass restart "$NAME" 2>&1 | cat >&2 || echo "restart reported an error; waiting for the VM anyway" >&2
  echo "waiting for the new boot to finish (up to ${timeout}s)..." >&2
  deadline=$((SECONDS + timeout))
  while [ "$SECONDS" -lt "$deadline" ]; do
    new="$(boot_id)" || new=""
    if [ -n "$new" ] && [ "$new" != "$old" ]; then
      state="$(boot_state)" || true      # exits non-zero for anything but "running"
      case "$state" in running|degraded) echo "VM is up ($state)" >&2; return 0 ;; esac
    fi
    sleep "${BOOT_POLL:-5}"
  done
  echo "the VM did not finish rebooting within ${timeout}s" >&2
  return 1
}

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
    vm_exec "$NAME" -- cloud-init status --wait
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
         echo "service runs in last 24h: $(journalctl -u traveldreamer-redraw.service --since "24 hours ago" --until now --no-pager | grep -c "Finished")"
         systemctl is-failed traveldreamer-redraw.service || true
         ls ~/traveldreamer/data 2>/dev/null || echo "(no data dir yet)"
         df -h / | tail -1; free -m | sed -n 2p'
    ;;
  logs)    need; vmx "journalctl -u traveldreamer-redraw.service -n ${1:-50} --no-pager" ;;
  offline) need; vmq "mkdir -p $APP/data && touch $APP/data/fail_fetch && sudo iptables -I OUTPUT -p tcp --dport 443 -j REJECT && echo 'outbound HTTPS blocked, fixture fetches failing'" ;;
  online)  need; vmq "rm -f $APP/data/fail_fetch && sudo iptables -D OUTPUT -p tcp --dport 443 -j REJECT && echo 'outbound HTTPS restored, fixture fetches working'" ;;
  set-date)
    need; [ $# -ge 1 ] || { echo 'usage: vm.sh set-date "2027-03-14 01:59:50"' >&2; exit 1; }
    vmq "sudo timedatectl set-ntp false && sudo timedatectl set-time '$1' && date"
    ;;
  ntp-on)  need; vmq 'sudo timedatectl set-ntp true && timedatectl | grep -i "synchronized"' ;;
  reboot)
    need
    restart_and_wait
    vmq 'systemctl is-enabled traveldreamer-redraw.timer && systemctl is-active traveldreamer-redraw.timer'
    ;;
  destroy) need; multipass delete --purge "$NAME" && echo "VM deleted" ;;
  *) sed -n '2,19p' "$0" ;;
esac
