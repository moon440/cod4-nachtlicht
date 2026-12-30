#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# Unpack the official mod tools into modtools/, lay the v1.1 update over them,
# then finish the copy of the game. One step after another, which is kind to a
# slow disk. Every step skips what is already there, so a rerun resumes.
cd "$(dirname "$0")/.." || exit 1
s=$(date +%s)
if [ ! -f modtools/.done ]; then
  # docs/model_pics: 3036 pictures of modern-war props, not needed to build.
  7z x -y -aos -omodtools dl/cod4mw_modtools_v1.zip '-x!docs/model_pics' > lists/unpack.log || exit 1
  7z x -y -aoa -omodtools dl/cod4mw_modtools_v1.1_update.zip >> lists/unpack.log || exit 1
  touch modtools/.done
fi
echo "tools unpacked after $(( $(date +%s) - s )) s: $(find modtools -type f | wc -l) files"
COD4=$(tr -d '\r' < folders.txt | sed -n 's/^COD4=//p')
MSYS_NO_PATHCONV=1 robocopy "$(cygpath -w "$COD4")" "$(cygpath -w "$PWD/game")" /E /XD players Mods /R:2 /W:2 /NFL /NDL /NP | tail -12
echo "all done after $(( $(date +%s) - s )) s"
