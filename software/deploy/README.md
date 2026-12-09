# Deploy and test environments

Run the commands on this page from the `software/` folder.

| Where | Purpose | How |
| --- | --- | --- |
| Laptop | Logic, render, full-day and year simulations | `.venv/bin/python -m pytest`, `python -m traveldreamer.simulate`, `python -m traveldreamer.simulate_year` |
| ARM64 VM (Multipass) | systemd timers, timezone and NTP, cold boot, deploy, failure drills, 7-day soak, using `PngDisplay` | `deploy/vm/vm.sh create` |
| Pi Zero WH | Speed, memory, SPI, the real panel | `deploy/deploy.sh` on the Pi (pulls, runs the tests, restarts only if they pass; otherwise rolls back) |

## VM quick start

```bash
brew install --cask multipass
deploy/vm/vm.sh create      # launches, installs, runs pytest, starts the hourly timer
deploy/vm/vm.sh status      # check it
```

The VM is Ubuntu 24.04 (Python 3.12), not Raspberry Pi OS (Python 3.11), and 1 CPU / 512 MB only approximates a Zero WH. It proves scheduling, deployment and recovery, not speed. Time the render on the real board.

## Failure drills (acceptance item 6)

| Drill | Command | Expect |
| --- | --- | --- |
| Wi-Fi or API loss | `vm.sh offline` ... `vm.sh online` (also fails fixture fetches, via `data/fail_fetch`) | Last good trio stays up; stale dot after 36 h |
| Stale marker, DST | `vm.sh set-date "2027-03-14 01:59:50"`, then `vm.sh ntp-on` | Correct redraws across the change |
| Cold boot | `vm.sh reboot` | Timer enabled and active with no help |
| Code push | edit, `vm.sh sync` | Tests still pass in the VM (`vm.sh setup`) |

Secrets are never copied to the VM. When the fetcher exists, put a test key in `~/traveldreamer/.env` inside the VM by hand.

Run all of these in one go, with PASS/FAIL output, then reset the VM for the soak: `deploy/vm/drills.sh`.

## Notes

- Units use `__APP__` and `__USER__` placeholders; `deploy/install-units.sh` fills them for whichever user and folder it runs from, so the same files work on the VM and the Pi.
- The redraw service runs `python -m traveldreamer.tick` every hour from 00:00 to 20:00.
