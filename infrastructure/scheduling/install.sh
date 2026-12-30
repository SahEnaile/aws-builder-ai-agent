#!/bin/bash
# Install and enable the daily systemd user timer.
set -euo pipefail
source_dir=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
project_dir=$(cd "$source_dir/../.." && pwd)
units_dir="${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user"

mkdir -p "$units_dir"
sed "s|@PROJECT_DIR@|$project_dir|g" "$source_dir/aws-builder-agent.service" \
    > "$units_dir/aws-builder-agent.service"
cp "$source_dir/aws-builder-agent.timer" "$units_dir/"

systemctl --user daemon-reload
systemctl --user enable aws-builder-agent.timer
systemctl --user restart aws-builder-agent.timer
systemctl --user list-timers aws-builder-agent.timer
