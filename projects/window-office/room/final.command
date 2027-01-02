set -e
blender -b Window-Office.blend --python-exit-code 1 -P room/tour.py -- final
blender -b --python-exit-code 1 -P color-grade.py -- room/tour-final room/final-jpg
