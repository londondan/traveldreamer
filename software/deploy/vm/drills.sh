#!/usr/bin/env bash
# Run every VM failure drill, print PASS/FAIL, then reset the VM so the 7-day soak starts clean.
#   deploy/vm/drills.sh          (about 6 minutes; wipes the VM's data/ and out/)
#   deploy/vm/drills.sh reset    only put the VM back to real time with empty data (also wipes)
set -uo pipefail

NAME="${VM_NAME:-traveldreamer}"
HERE="$(cd "$(dirname "$0")" && pwd)"
WAIT="${TIMER_WAIT:-100}"            # timers may fire up to a minute late (AccuracySec)
UNIT=traveldreamer-redraw
FAILS=0
. "$HERE/lib.sh"

vmx() { vm_exec_limit "${CMD_LIMIT:-120}" "$NAME" -- bash -lc "$1"; }
ticks() { vmx "journalctl -u $UNIT.service -o cat --no-pager | grep 'TickResult' || true"; }
count() { ticks | grep -c TickResult || true; }
since() { ticks | tail -n +"$(( $1 + 1 ))"; }                 # tick lines logged after the first $1
check() {  # check "label" "text" "regex"
  if printf '%s\n' "$2" | grep -Eq "$3"; then echo "PASS  $1"
  else echo "FAIL  $1"; printf '%s\n' "$2" | tail -3 | sed 's/^/      /'; FAILS=$((FAILS + 1)); fi
}
clock() { vmx "sudo timedatectl set-ntp false; sleep 2; sudo timedatectl set-time '$1'"; }
run_now() { vmx "sudo systemctl start $UNIT.service"; }
wipe() { vmx 'rm -rf ~/traveldreamer/data ~/traveldreamer/out'; }

# systemd remembers a timer's last (simulated, future) trigger in memory, so cleaning its saved
# state is not enough: without the reboot the next run stays scheduled in 2027.
reset_vm() {
  echo "--- resetting the VM to real time with empty data"
  "$HERE/vm.sh" online >/dev/null 2>&1 || true
  vmx "sudo systemctl stop $UNIT.timer; sudo timedatectl set-ntp true; sleep 20
       sudo systemctl clean --what=state $UNIT.timer"
  wipe
  "$HERE/vm.sh" reboot >/dev/null || { echo "FAIL  reset: the VM did not come back from the reboot"; exit 1; }
  vmx "date; echo \"NTP synchronized: \$(timedatectl show -p NTPSynchronized --value)\"
       systemctl list-timers $UNIT.timer --no-pager | head -2"
  local next
  next="$(vmx "echo \$(( \$(date -d \"\$(systemctl show $UNIT.timer -p NextElapseUSecRealtime --value)\" +%s) - \$(date +%s) ))")"
  if [[ "$next" =~ ^[0-9]+$ ]] && [ "$next" -le 36000 ]; then echo "PASS  next run is $((next / 60)) minutes away"
  else echo "FAIL  reset: the next run is not within 10 hours (seconds: ${next:-unknown})"; exit 1; fi
}

vm_exec_limit 30 "$NAME" -- true || { echo "cannot reach the VM '$NAME'" >&2; exit 1; }
trap reset_vm EXIT
if [ "${1:-}" = reset ]; then exit 0; fi             # `drills.sh reset`: only the clean-up

echo "--- 1. cold boot"
if ! "$HERE/vm.sh" reboot >/dev/null; then
  echo "FAIL  the VM did not come back from the reboot; stopping the drills"
  exit 1
fi
check "timer is active after a reboot" "$(vmx "systemctl is-active $UNIT.timer")" '^active'

echo "--- 2. first boot, empty database (daytime: nothing to fetch)"
wipe; n=$(count); clock "2026-12-10 12:30:00"; run_now
check "shows the warming-up screen" "$(since "$n")" 'warming_up=True'

echo "--- 3. the timer itself fires the 03:00 fetch (waiting ${WAIT}s)"
n=$(count); clock "2026-12-11 02:59:50"; sleep "$WAIT"
check "timer run fetched and picked" "$(since "$n")" 'picked=True'

echo "--- 4. outage"
"$HERE/vm.sh" offline >/dev/null
n=$(count); clock "2026-12-12 03:00:05"; run_now; out="$(since "$n")"
check "fetch fails" "$out" "failed=\['"
check "yesterday's trio stays up, not yet stale" "$(printf '%s\n' "$out" | tail -1)" 'stale=False, warming_up=False'
n=$(count); clock "2026-12-12 16:00:00"; run_now
check "stale dot after 36 hours" "$(since "$n" | tail -1)" 'stale=True, warming_up=False'

echo "--- 5. recovery"
"$HERE/vm.sh" online >/dev/null
n=$(count); clock "2026-12-13 03:00:05"; run_now; out="$(since "$n")"
check "next 03:00 picks a new trio" "$out" 'picked=True'
check "stale dot clears" "$(printf '%s\n' "$out" | tail -1)" 'stale=False'

echo "--- 6. spring-forward night (waiting ${WAIT}s)"
n=$(count); clock "2027-03-14 01:59:50"; sleep "$WAIT"
check "clock jumped to daylight time" "$(vmx 'date +%H:%Z')" '^03:EDT'
check "fetch and pick ran across the change" "$(since "$n")" 'picked=True'

echo
if [ "$FAILS" -eq 0 ]; then echo "ALL DRILLS PASSED"; else echo "$FAILS check(s) FAILED"; fi
