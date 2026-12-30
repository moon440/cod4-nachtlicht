#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# Build one mission with the official tools: tools/build_map.sh ger_bunker
# After a change to scripts or text only: tools/build_map.sh ger_bunker link
# Each step's output goes to lists/; the first step that fails stops the build.
cd "$(dirname "$0")/.." || exit 1
M=$1; ROOT=$(cygpath -m "$PWD/game")
python tools/soldiers.py && python "tools/maps/$M.py" && python tools/check.py "$M" || exit 1
cp -r src/raw/. game/raw/ && cp src/ger_keys.cfg game/main/ && cp src/map_source/*.map game/map_source/ && cp src/zone_source/*.csv game/zone_source/
step() { name=$1; shift; echo "== $name"; "$@" > "lists/${M}_$name.log" 2>&1; code=$?; tail -4 "lists/${M}_$name.log"; [ $code = 0 ] || { echo "$name failed ($code), see lists/${M}_$name.log"; exit 1; }; }
if [ "$2" != link ]; then
# -leakTest: a hole in the walls stops the build here; a tight map compiles as usual.
step bsp   game/bin/cod4map.exe -platform pc -leakTest -loadFrom "$ROOT/map_source/$M.map" "$ROOT/raw/maps/$M"
step light game/bin/cod4rad.exe -platform pc -fast -threads $(( ($(nproc) + 1) / 2 )) "$ROOT/raw/maps/$M"
# The soldiers' paths are worked out by the tools' own copy of the game, off screen; it ends by itself.
step paths python tools/hidden.py 90 sp_tool.exe +set usefastfile 0 +set g_connectpaths 2 +devmap "$M"
cp game/main/console.log "lists/${M}_paths_log.txt"
grep -q 'Saving paths done' game/main/console.log || { echo 'FAILED: the paths were not saved'; tr -d '\r' < game/main/console.log | grep -i 'com_errorMessage\|overlap' | tail -5; exit 1; }
python tools/paths.py "$M" || { echo 'FAILED: soldiers cannot get everywhere'; exit 1; }
# What shiny things mirror; without it everything that shines is red. With two
# drawing threads, or developer 1, all faces but the first come out magenta.
mkdir -p game/Mods/gertest/maps && cp tools/pilot/maps/*.gsc game/Mods/gertest/maps/
before=$(md5sum < "game/raw/maps/$M.d3dbsp")
step mirrors python tools/hidden.py 100 sp_tool.exe +set usefastfile 0 +set fs_game mods/gertest \
	+set r_smp_backend 0 +set sys_smp_allowed 0 +set thereisacow 1337 +set loc_warnings 0 +set r_reflectionProbeGenerate 1 +set r_reflectionProbeRegenerateAll 1 +set r_reflectionProbeGenerateExit 1 +set ui_autoContinue 1 +devmap "$M"
[ "$before" = "$(md5sum < "game/raw/maps/$M.d3dbsp")" ] && { echo 'the reflections were not saved, see game/Mods/gertest/console.log'; exit 1; }
fi
( cd game/bin && ./linker_pc.exe -language english "$M" ) > "lists/${M}_link.log" 2>&1; echo "== link ($?)"
grep -i -E 'error|missing|could not' "lists/${M}_link.log" | sort | uniq -c | sort -rn | head -20
ls -la "game/zone/english/$M.ff"
# CoD4 reads levels only from its own install: one file per mission goes there, and
# it replaces nothing of the game's.
INSTALL="$(tr -d '\r' < folders.txt | sed -n 's/^COD4=//p')/zone/english"
case $M in ger_*) cp "game/zone/english/$M.ff" "$INSTALL/" && echo "copied to the install";; esac
