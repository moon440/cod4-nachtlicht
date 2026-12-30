# Nachtlicht, a campaign for Call of Duty 4

Six single player missions for Call of Duty 4 (PC). You play Feldwebel Anton Keller, a German army engineer whose squad guards a "radio plant" under the Fuehrerbunker in April 1945. It isn't a radio plant. There is a machine behind the wall, the Soviets know about it, and it doesn't only go to other places.

It's science fiction. The machine, the works in mission 3, the people and the story are made up. It's told from the German side because that's who the story is about. It isn't meant to promote anybody's politics.

## Missions

| | Level | Where and when | What you mostly do |
|---|---|---|---|
| 1 | `ger_bunker` | Berlin, April 1945 | hold the garden, then the machine |
| 2 | `ger_eule` | Owl Mountains, November 1938 | sneak in, then chase |
| 3 | `ger_nordlicht` | Works Nordlicht, August 1944 | ride through the hall, then race the clock |
| 4 | `ger_base211` | Antarctica, February 1952 | fight in a storm, then fly |
| 5 | `ger_tunguska` | Siberia, October 1929 | stealth, alone, in the dark |
| 6 | `ger_nachtlicht` | Berlin again, an hour earlier | sabotage, sneaking, two endings |

There are hidden rooms and papers in every mission. Some of them change what you can do.

## What is in here and what isn't

This is the source: maps, scripts, texts and the tools that build them. There are no finished level files (`.ff`). They contain models, textures and sounds from Call of Duty 4 and World at War, and those belong to Activision, so I can't share them. You have to build the levels from your own copies of the games.

## What you need

- Windows, and Call of Duty 4 on Steam
- Call of Duty: World at War (the uniforms, weapons and furniture are converted from it)
- the official CoD4 mod tools and [OpenAssetTools](https://github.com/Laupetin/OpenAssetTools) 0.34.1 (`tools/fetch.sh` downloads both)
- Git Bash or MSYS2, 7-Zip, ffmpeg, and Python 3 with Pillow and numpy

## Building

Put your own folders into `folders.txt` first. Then, in Git Bash, from this folder:

1. `mkdir -p dl lists oat && sh tools/fetch.sh`
2. `sh tools/unpack.sh` unpacks the mod tools into `modtools` and copies the game into `game`. Your install isn't used for building.
3. Move the tool folders from `modtools` into `game`, and unpack `dl/oat-windows.zip` into `oat`.
4. `sh tools/dump.sh` reads the models out of World at War.
5. `python tools/waw_models.py` converts them. This takes about ten minutes.
6. Put the posters and records into `dl/archive` (list below), then run `python tools/prototypes.py` and `python tools/propaganda.py`.
7. Use OpenAssetTools to unpack the script files of the game's `common.ff` into `game/raw` (`--include-assets rawfile`).
8. `sh tools/build_map.sh ger_bunker`, and the same for the other five.

The last step copies one file per mission into `zone/english` of your CoD4 folder, because the game only loads levels from there. It doesn't replace any of the game's own files. To uninstall, delete the `ger_*.ff` files.

I've only set this up on one PC, so expect a few rough edges.

## Playing

Start Steam, then run `play.cmd`. `play mission 2.cmd` to `play mission 6.cmd` start at a later mission. Settings and saves stay in the `game` folder.

Your usual keys work. X holds time back for a moment, once you have that. N switches the infrared sight.

## Posters and records

`tools/propaganda.py` expects these in `dl/archive`:

| File | From |
|---|---|
| `feind.jpg` | Wikimedia Commons, "DB Museum Nuernberg - Feind hoert mit! (Eisenbahn).jpg" |
| `raeder.jpg` | Wikimedia Commons, "Raeder muessen rollen.tif", saved as a JPEG |
| `koeniggraetzer.ogg` | Wikimedia Commons, "Koeniggraetzer Marsch 1939.ogg" |
| `anker.ogg` | Wikimedia Commons, "Anker-5387-10815.ogg" |
| `sportpalast2.oga` | Wikimedia Commons, "1943-02-18 Goebbels Sportpalast 2 of 2.oga" |
| `kohlenklau.jpg` | germanhistorydocs.org, image 5157 |
| `waw/` | `speech_01.wav` and `static_00.wav` from World at War |

## Changing things

Each map is a Python file in `tools/maps`, which writes the `.map` in `src/map_source`. The scripts are in `src/raw/maps`: `_ger.gsc` is shared by all missions, `_ger_sneak.gsc` is the stealth. All texts are in `src/raw/english/localizedstrings`. `python tools/check.py ger_bunker` finds most typos before a build. `tools/pilot.sh` plays a mission by itself and reports script errors.

## License

GPL v3 or later for everything in this repository, see `LICENSE`. Call of Duty is a trademark of Activision. This is a fan project and has nothing to do with them.
