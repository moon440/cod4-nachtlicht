#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# Let the pilot (tools/pilot/) play ger_bunker from start to end in the mod
# tools' own build, off screen and at four times the speed: tools/pilot.sh [seconds] [+set start lab ...]
# MISSION=ger_eule plays another mission than the first.
# PILOT=walk sends one soldier to every place instead, to prove the paths.
# It proves that the script can be finished, not that a player finds it fun.
cd "$(dirname "$0")/.." || exit 1
LIMIT=${1:-110}; [ $# -gt 0 ] && shift
mkdir -p game/Mods/gertest/maps && cp tools/pilot/maps/*.gsc game/Mods/gertest/maps/ && cp -r src/raw/. game/raw/
UNTIL="PILOT_DONE|script (compile|runtime) error" python tools/hidden.py "$LIMIT" sp_tool.exe +set usefastfile 0 +set fs_game mods/gertest +set pilot "${PILOT:-1}" \
	+set developer 1 +set developer_script 1 +set pilot_speed "${SPEED:-4}" "$@" +devmap "${MISSION:-ger_bunker}" | cut -c1-300
LOG=game/Mods/gertest/console.log
tr -d '\r' < $LOG | grep -E "^ *PILOT|couldn't (find path|spawn)" | grep -v 'Soviet from' | sed -E 's/entity [0-9]+/entity/' | awk '!seen[$0]++' | head -90
echo "Soviets seen: $(grep -c 'PILOT.*Soviet from' $LOG), of these with an enemy: $(grep -c 'PILOT.*has an enemy' $LOG), moved less than 60: $(grep -cE 'PILOT.* moved [1-5]?[0-9],' $LOG)"
tr -d '\r' < $LOG | grep -A12 -E 'script (runtime|compile) error' | grep -v -E '^ *\*+$|Error: called from|^--$' | awk '!seen[$0]++' | head -30 | cut -c1-170
