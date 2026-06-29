#!/usr/bin/env bash
set -euo pipefail

docker build -t gupiao .
docker run --rm gupiao --screen "$@"
