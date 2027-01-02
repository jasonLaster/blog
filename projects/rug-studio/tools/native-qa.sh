#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
bash mac/build.sh
app="$(cat cache/build-folder)/Rug Studio.app"
"$HOME/dining-rug-studio-shared/gpu.sh" /usr/bin/python3 -IB tools/native-bundle.py "$app" "$@"
