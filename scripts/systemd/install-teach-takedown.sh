#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$HOME/.config/systemd/user"
cp "$here/teach-takedown.service" "$here/teach-takedown.timer" "$HOME/.config/systemd/user/"
systemctl --user daemon-reload
systemctl --user enable --now teach-takedown.timer
systemctl --user list-timers teach-takedown.timer
