set -e
blender -b Desk-Studio.blend --python-exit-code 1 -P color-studio.py
blender -b --python-exit-code 1 -P color-grade.py -- color-raw color-renders
