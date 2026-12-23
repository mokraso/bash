#!/bin/bash

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

export HOST_UID=$(id -u)
export HOST_GID=$(id -g)

# `cu stop` -> stop container (giữ nguyên data, chỉ biến mất khỏi `docker container ps`)
if [ "$1" = "stop" ]; then
    docker compose stop
    exit 0
fi

# docker compose up -d --build
docker compose up -d

# `cu 0` -> vào bằng root
if [ "$1" = "0" ]; then
    docker compose exec -u root cnginx bash
else
    docker compose exec cnginx bash
fi

