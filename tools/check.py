# SPDX-License-Identifier: GPL-3.0-or-later
"""check.py - catches, in a second, what the game would only report by failing
to load: names a mission's script, map, text and models do not agree on.

    python tools/check.py ger_bunker
"""
import glob
import os
import re
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
SRC, RAW = os.path.join(ROOT, 'src', 'raw'), os.path.join(ROOT, 'game', 'raw')


def read(path):
    with open(path, encoding='latin-1') as f:
        return f.read().replace('\r', '')


def code(path):
    """A script without its comments."""
    return re.sub(r'/\*.*?\*/|//[^\n]*', '', read(path), flags=re.S)


def functions(path):
    return set(re.findall(r'^(\w+)\s*\([^)]*\)\s*\{', code(path), re.M))


def find(relative):
    return next((p for p in (os.path.join(SRC, relative), os.path.join(RAW, relative)) if os.path.exists(p)), None)


def blocks(world):
    """Every fixed block of the map as (lowest corner, highest corner); the light boxes are not solid."""
    out = []
    for brush in re.findall(r'^\{\n((?: \([^\n]*\n)+)\}', world.split('"classname"')[1], re.M):
        if ') lightgrid_volume ' in brush:
            continue
        points = [tuple(map(float, p.split())) for p in re.findall(r'\(([^()]*)\)', brush) if len(p.split()) == 3]
        out.append(tuple(tuple(f(p[a] for p in points) for a in range(3)) for f in (min, max)))
    return out


def engine_calls():
    """Every name CoD4's own scripts call: the engine's functions are among them."""
    seen = set()
    for path in glob.glob(os.path.join(RAW, 'maps', '*.gsc')) + glob.glob(os.path.join(RAW, 'common_scripts', '*.gsc')):
        seen |= {n.lower() for n in re.findall(r'\b(\w+)\s*\(', code(path))}
    return seen


def main(mission):
    wrong = []
    world = read(os.path.join(ROOT, 'src', 'map_source', mission + '.map'))
    names = set(re.findall(r'^"targetname" "([^"]+)"', world, re.M))
    text = set(re.findall(r'^REFERENCE\s+(\w+)', read(os.path.join(SRC, 'english', 'localizedstrings', mission + '.str')), re.M))
    shared = set(re.findall(r'^REFERENCE\s+(\w+)', read(os.path.join(SRC, 'english', 'localizedstrings', 'ger.str')), re.M))
    prefix = mission.upper() + '_'
    engine = engine_calls()
    zone = read(os.path.join(ROOT, 'src', 'zone_source', mission + '.csv'))

    scripts = [os.path.join(SRC, 'maps', f) for f in (mission + '.gsc', '_ger.gsc', '_ger_sneak.gsc')]
    if '_ger_sneak' not in read(scripts[0]):
        scripts.pop()
    for path in scripts:
        src, name = code(path), os.path.basename(path)
        for a, b in ('{}', '()', '[]'):
            if src.count(a) != src.count(b):
                wrong.append(f'{name}: {src.count(a)} "{a}" but {src.count(b)} "{b}"')
        known = functions(path)
        for inc in re.findall(r'#include\s+([\w\\]+);', src):
            at = find(inc.replace('\\', '/') + '.gsc')
            known |= functions(at) if at else set()
            if not at:
                wrong.append(f'{name}: no script {inc}')
        for inc in re.findall(r'#include\s+([\w\\]+);', src):        # one name twice stops the level loading
            at = find(inc.replace('\\', '/') + '.gsc')
            for twice in sorted({f.lower() for f in functions(path)} & {f.lower() for f in functions(at)} if at else ()):
                wrong.append(f'{name}: {twice}() is also in {inc}')
        known = {k.lower() for k in known}
        for n in sorted(set(re.findall(r'(?<![\\:\w])(\w+)\s*\(', src))):
            if n.lower() not in known | engine | {'if', 'for', 'while', 'switch', 'return', 'wait'}:
                wrong.append(f'{name}: nobody has a function {n}()')
        for script, func in re.findall(r'([\w\\]+)::(\w+)', src):
            at = find(script.replace('\\', '/') + '.gsc')
            if not at or func not in functions(at):
                wrong.append(f'{name}: no {script}::{func}')
        for func in re.findall(r'(?<![\w])::(\w+)', src):
            if func not in functions(path):
                wrong.append(f'{name}: no ::{func}')
        for ref in set(re.findall(r'&"(\w+)"', src)):
            if ref.startswith('GER_') and ref.removeprefix(prefix) not in text and ref.removeprefix('GER_') not in shared:
                wrong.append(f'{name}: no text for {ref}')
        for fx in re.findall(r'loadfx\(\s*"([^"]+)"', src):
            if not find(f'fx/{fx}.efx'):
                wrong.append(f'{name}: no effect {fx}')
    script = code(scripts[0])
    both = ''.join(code(p) for p in scripts)
    for call in (r'getent(?:array)?\(\s*"([^"]+)"\s*,\s*"targetname"', r'trigger_wait_targetname\(\s*"([^"]+)"',
                 r'(?:spawn_group|spawn_one|fight_wave|teleport_player)\(\s*"([^"]+)"\s*[,)]',
                 r'next_objective\([^,]+,\s*"([^"]+)"', r'send_to\(\s*"([^"]+)"', r'send_group\([^,]+,\s*"([^"]+)"',
                 r'fight_wave\([^,]+,\s*"([^"]+)"', r'charge(?:_bell)?\([^,]+,\s*"([^"]+)"', r'charge(?:_bell)?\(\s*"([^"]+)"', r'everyone_to\(\s*"([^"]+)"', r'spawn_group\([^,)]+,\s*"([^"]+)"'):
        for n in set(re.findall(call, both)):
            # "obj_charge_" + number: any name that begins so will do.
            # The Bell's own parts matter only to a mission that has one.
            if n not in script and 'charge_bell(' not in script:
                continue
            if n == 'chalk' and 'time_slip(' not in script or n.endswith('hidden') and 'hidden_room(' not in script or n == 'hidden_panel' and 'hidden_room(' not in script:
                continue
            if n not in names and not (n.endswith('_') and any(k.startswith(n) for k in names)):
                wrong.append(f'the map has nothing called {n}')
    # Set down inside a block, be it a rail 4 units high, the player can never move again.
    for key, name in set(re.findall(r'^"(target|script_noteworthy)" "((?:\w+_)?\w+)"', world, re.M)):
        if name not in names and (key == 'target' or re.search(r'_\d+$', name)):        # a round's point: name_0, name_1 ...
            wrong.append(f'{mission}.map: {key} "{name}" is nowhere in the map')
    solid = blocks(world)
    for up, call in ((8, r'teleport_player\(\s*"([^"]+)"'), (0, r'player setOrigin\(\s*getent\(\s*"([^"]+)"')):
        for n in set(re.findall(call, script)):
            for spot in re.findall(r'"origin" "([^"]+)"', ''.join(e for e in re.findall(r'\{[^{}]*\}', world) if f'"targetname" "{n}"' in e)):
                x, y, z = map(float, spot.split())
                if any(lo[0] - 15 < x < hi[0] + 15 and lo[1] - 15 < y < hi[1] + 15 and lo[2] < z + up + 70 and hi[2] > z + up for lo, hi in solid):
                    wrong.append(f'the player is set down inside a block at {n} ({spot})')
    for hint in set(re.findall(r'^"hintstring" "([^"]+)"', world, re.M)):
        if hint.removeprefix(prefix) not in text and hint.removeprefix('GER_') not in shared:
            wrong.append(f'the map asks for text {hint}')
    for model in set(re.findall(r'^"model" "([^"]+)"', world, re.M)):
        if not os.path.exists(os.path.join(RAW, 'xmodel', model)):
            wrong.append(f'the map wants model {model}')
    for look in set(re.findall(r'^ \([^()]*\) \([^()]*\) \([^()]*\) (\S+) ', world, re.M)):       # a wrong name is drawn as a green pattern
        if not os.path.exists(os.path.join(RAW, 'materials', look)):
            wrong.append(f'no surface called {look}')
    for kind in set(re.findall(r'^"classname" "actor_(\w+)"', world, re.M)):
        at = find(f'aitype/{kind}.gsc')
        if not at:
            wrong.append(f'no soldier type {kind}')
            continue
        for look in re.findall(r'character\\(\w+)::main', code(at)):
            for model in re.findall(r'precacheModel\(\s*"([^"]+)"', code(find(f'character/{look}.gsc'))):
                if not os.path.exists(os.path.join(RAW, 'xmodel', model)):
                    wrong.append(f'{look} wears {model}, which is not converted')
    # A spoken line stands on one row; about 115 letters fit across the screen.
    with open(os.path.join(ROOT, 'src', 'raw', 'english', 'localizedstrings', mission + '.str'), encoding='utf-8') as f:
        for n, line in re.findall(r'REFERENCE\s+(L_\w+)\s+LANG_ENGLISH\s+"([^"]*)"', f.read()):
            if len(line) > 110:
                wrong.append(f'{n} is too long for the screen ({len(line)} letters)')

    # Text on a HUD element has to be precached; objectives and start names need not.
    ready = set(re.findall(r'precacheString\(\s*&"([^"]+)"', both))
    for n in sorted(set(re.findall(r'&"(' + prefix + r'(?!START|OBJ)\w+)"', both)) - ready):
        wrong.append(f'text {n} is not precached')
    # A model only the script asks for has to be named in the zone list as well.
    for model in set(re.findall(r'precacheModel\(\s*"([^"]+)"', both)):
        if f'\nxmodel,{model}\n' not in zone:
            wrong.append(f'the zone list lacks xmodel,{model}')
    # Our own sounds, for this mission, with their files (CoD4's are in its archives).
    sounds = {r[0]: r for r in (line.split(',') for line in read(os.path.join(SRC, 'soundaliases', 'ger.csv')).split('\n')) if len(r) > 11}
    for n in sorted(set(re.findall(r'"(ger_(?:radio|slip|speech)_\w+)"', script))):
        if n not in sounds or mission not in sounds[n][11].split():
            wrong.append(f'ger.csv has no sound {n} for {mission}')
        elif sounds[n][1].startswith('ger/') and not os.path.exists(os.path.join(RAW, 'sound', sounds[n][1])):
            wrong.append(f'no recording {sounds[n][1]}: run tools/propaganda.py')
    for look in set(re.findall(r'^(ger_poster_\w+)$', world, re.M)):
        if not os.path.exists(os.path.join(RAW, 'materials', look)):
            wrong.append(f'the map hangs {look}, which is not converted: run tools/propaganda.py')
    unused = sorted(t for t in text if prefix + t not in both and prefix + t not in world)
    print(f'{mission}: ' + (f'{len(wrong)} problems' if wrong else 'everything the parts name exists'))
    print(''.join(f'  {w}\n' for w in wrong[:40]) + (f'  text nobody shows: {", ".join(unused)}' if unused else ''))
    return bool(wrong)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
