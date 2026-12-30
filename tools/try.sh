#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# Try a mission in the real game, off screen: what the log complains about, and
# lists/shots.png with up to six pictures.
#   tools/try.sh ger_bunker 48 "22 30 38 46" [+set start garden ...]
cd "$(dirname "$0")/.." || exit 1
M=$1 LIMIT=$2 SHOTS=$3; export SHOTS; shift 3
rm -f lists/shot_*.png lists/shots.png lists/shot.log
python tools/hidden.py "$LIMIT" install +set thereisacow 1337 +exec ger_keys.cfg "$@" +devmap "$M" > lists/run.txt 2>&1; code=$?
cut -c1-300 lists/run.txt; [ $code = 3 ] && exit 3
tr -d '\r' < game/main/console.log | sed -n "/Loading fastfile $M/,\$p" | grep -v -E 'iwd|^$|dvar set|bg_shock|Domain is|channel|^---' > lists/try.log
# every different script error once, with the lines it came through
grep -A12 'script runtime error' lists/try.log | grep -v -E '^ *\*+$|Error: called from|^--$' | cut -c1-170 | awk '!seen[$0]++' | head -40
grep -E '^ *\(-?[0-9.]+ -?[0-9.]+ -?[0-9.]+\)' lists/try.log | head -20            # where viewpos (key V) says he stands
grep -E 'ERROR|WARNING|Error: (Could|Waited)|missing' lists/try.log | sort | uniq -c | sort -rn | head -20 | cut -c1-170
sleep 1
python - <<'PICTURES'
import glob
from PIL import Image
f = sorted(glob.glob('lists/shot_*.png'))[:6]
if f:
    sheet = Image.new('RGB', (1280, 480 * ((len(f) + 1) // 2)))
    for i, p in enumerate(f):
        sheet.paste(Image.open(p).convert('RGB').resize((640, 480)), (640 * (i % 2), 480 * (i // 2)))
    sheet.save('lists/shots.png')
print(len(f), 'pictures')
PICTURES
[ -s lists/shot.log ] && head -4 lists/shot.log | cut -c1-200
exit 0
