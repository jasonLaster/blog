#!/bin/zsh
set -eu
cd -- "${0:A:h}"
export PATH="/opt/homebrew/bin:/usr/local/bin:$HOME/.local/bin:$PATH"
if ! curl --fail --silent http://127.0.0.1:4317/api/status >/dev/null; then
  node scripts/launch.mjs
  for i in {1..25}; do
    if curl --fail --silent http://127.0.0.1:4317/api/status >/dev/null; then break; fi
    sleep 0.2
  done
fi
curl --fail --silent http://127.0.0.1:4317/api/status >/dev/null || { echo 'Sift did not start. See data/server.log.'; exit 1; }
open http://127.0.0.1:4317/
