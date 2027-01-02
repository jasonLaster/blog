#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
P="$HOME/dining-rug-studio/.venv/bin/python"
node tools/views.cjs 'day2-windows,navy,sunny,156,1.66' 'day2-corner,navy,sunny,-149,1.65' 'day2-entry,current,sunny,entry,1.55,1,0,0,900,1200' 'cloud2-entry,current,overcast,entry,1.55,1,0,0,900,1200' 'cloud2-windows,navy,overcast,156,1.66' 'night2-windows,navy,evening,156,1.66' 'night2-entry,navy,evening,entry,1.55,1,0,0,900,1200' >cache/logs/gloss-production 2>&1
"$P" tools/sheet.py checks/lighting-assessment.jpg 2 490x345 checks/day2-windows.png rug-studio/dist/images/navy__windows__sunny.jpg checks/cloud2-windows.png rug-studio/dist/images/navy__windows__overcast.jpg checks/night2-windows.png rug-studio/dist/images/navy__windows__evening.jpg
"$P" tools/sheet.py checks/entry-assessment.jpg 3 282x330 checks/day2-entry.png checks/cloud2-entry.png checks/night2-entry.png rug-studio/dist/images/{current__toward_kitchen__sunny,current__toward_kitchen__overcast,navy__toward_kitchen__evening}.jpg
