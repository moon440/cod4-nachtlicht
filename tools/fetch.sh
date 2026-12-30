#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# Fetch the official CoD4 mod tools and OpenAssetTools into dl/. The big file is
# fetched in four ranges at once; finished ranges are kept, so a rerun resumes.
cd "$(dirname "$0")/../dl" || exit 1
IA=https://archive.org/download/cod4-modern-warfare-mod-tools
BIG=cod4mw_modtools_v1.zip; SIZE=632755300; N=4; STEP=$((SIZE / N + 1))
part() {
  a=$(($1 * STEP)); b=$((a + STEP - 1)); [ $b -ge $SIZE ] && b=$((SIZE - 1))
  want=$((b - a + 1)); have=$(stat -c %s "$BIG.$1" 2>/dev/null || echo 0)
  while [ "$have" -lt "$want" ]; do
    curl -sfL --retry 5 -r $((a + have))-$b "$IA/$BIG" >> "$BIG.$1" || sleep 3
    now=$(stat -c %s "$BIG.$1"); [ "$now" = "$have" ] && { echo "part $1 stuck"; return 1; }
    have=$now
  done
}
if [ ! -f "$BIG" ]; then
  for i in 0 1 2 3; do part $i & done; wait
  cat "$BIG.0" "$BIG.1" "$BIG.2" "$BIG.3" > "$BIG.tmp"
  echo "6753f3f678e4a3d832b7ada97872a26f  $BIG.tmp" | md5sum -c - && mv "$BIG.tmp" "$BIG" && rm -f "$BIG".[0-3]
fi
UP=cod4mw_modtools_v1.1_update.zip
[ -f $UP ] || curl -sfL --retry 5 -o $UP "$IA/$UP"
echo "09805ea5731b7e2683a72a64d34d02e5  $UP" | md5sum -c -
[ -f oat-windows.zip ] || curl -sfL --retry 5 -o oat-windows.zip https://github.com/Laupetin/OpenAssetTools/releases/download/v0.34.1/oat-windows.zip
ls -l
