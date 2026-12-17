#!/bin/bash
set -euo pipefail

export DEBIAN_FRONTEND=noninteractive

apt-get update

apt-get install -y \
    docker.io \
    docker-compose-v2 \
    git \
    xvfb \
    x11vnc \
    xauth \
    x11-utils \
    openbox \
    tmux

systemctl enable --now docker

usermod -aG docker ubuntu

install -d -m 700 \
    -o ubuntu \
    -g ubuntu \
    /home/ubuntu/.vnc
