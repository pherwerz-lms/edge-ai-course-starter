#!/usr/bin/env bash
# Opens the practice machine. This folder is /work inside it.
cd "$(dirname "$0")" || exit 1
docker run -it --rm --name edge --hostname edge -u "$(id -u):$(id -g)" -v "$PWD:/work" edge-machine
