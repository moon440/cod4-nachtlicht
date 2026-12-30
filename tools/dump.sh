#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# Read models, materials and pictures out of an installed World at War, two levels
# side by side; about a minute each. Nothing there is changed.
cd "$(dirname "$0")/.." || exit 1
W=$(tr -d '\r' < folders.txt | sed -n 's/^WAW=//p')
mkdir -p lists
one() {
	oat/Unlinker.exe --no-color --include-assets material,image --search-path "$W/main" -o "dump/$1" "$W/zone/english/$1.ff" > "lists/dump_$1.log" 2>&1 &&
	oat/Unlinker.exe --no-color --include-assets xmodel --model-format XMODEL_EXPORT --search-path "$W/main" -o "dump_export/$1" "$W/zone/english/$1.ff" > "lists/dump_xe_$1.log" 2>&1
	echo "$1: code $?"
}
one ber1 & one nazi_zombie_factory & wait
