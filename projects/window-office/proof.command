set -e
blender -b Desk-Studio.blend --python-exit-code 1 -P color-studio.py -- test
blender -b --python-exit-code 1 -P rug_grade.py -- proof-raw proof .36
