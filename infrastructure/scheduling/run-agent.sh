#!/bin/bash
# Run the agent without a terminal. Arguments replace the container command.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/../.."

export HOST_UID HOST_GID
HOST_UID=$(id -u)
HOST_GID=$(id -g)
export XAUTHORITY="${XAUTHORITY:-$HOME/.Xauthority}"

# The network may still be coming up right after login or resume.
for _ in {1..60}; do
    getent hosts builder.aws.com >/dev/null && break
    sleep 2
done

# The fixed name prevents two scheduled runs from sharing the browser profile.
exec docker compose run --rm -T --name aws-builder-agent-scheduled app "$@"
