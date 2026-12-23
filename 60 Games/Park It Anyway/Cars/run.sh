# bash run.sh [fast] Car Car ... : builds the named cars side by side
BL="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; f=""; [ "$1" = fast ] && f=fast && shift
for c in "$@"; do ("$BL" --background --python cars.py -- $c $f > "exports/$c.log" 2>&1) & done; wait
for c in "$@"; do grep -hE "^CAR|  size|Error|error|cars.py\", line" "exports/$c.log"; done
