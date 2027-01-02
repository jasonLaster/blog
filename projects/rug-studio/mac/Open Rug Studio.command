#!/bin/zsh
set -eu
cd "$(dirname "$0")"
app="$PWD/Rug Studio.app"
if /usr/bin/open "$app" ; then
  exit 0
fi
echo 'Launching Rug Studio in Terminal. To quit, press Control-C.'
exec /usr/bin/python3 -IBu "$app/Contents/Resources/server.py"
