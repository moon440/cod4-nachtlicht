# SPDX-License-Identifier: GPL-3.0-or-later
"""pieces.py - what the campaign's maps are put together from: doors, stairs,
lamps, props, soldiers, triggers and the points soldiers walk along.

    from pieces import *        gives an empty map `m` and the functions below

A map script places its rooms and things and ends with finish().
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
from mapkit import Map, WALL                                          # noqa: E402

BARE = dict(floor='ch_concrete_floor01', wall='ch_concretewall03', ceil='ch_concrete_ceiling_01')

m = Map()
exported = 0
NODES = []


def node(x, y, z, kind='node_pathnode', **keys):
    # Two points on one spot stop the path tool ("Overlapping path nodes").
    if any(abs(x - a) < 24 and abs(y - b) < 24 and abs(z - c) < 40 for a, b, c in NODES):
        return
    NODES.append((x, y, z))
    m.entity(kind, (x, y, z + 8), **keys)


def blocked(x, y, z, grow=20):
    return any(lo[0] - grow < x < hi[0] + grow and lo[1] - grow < y < hi[1] + grow and lo[2] < z + 64 and hi[2] > z + 18
               for lo, hi, _ in m.solids)


def ground(x, y, z):
    """The top of a block low enough to step onto, or the floor."""
    return max([z] + [hi[2] for lo, hi, _ in m.solids if z < hi[2] <= z + 18 and lo[2] <= z
                      and lo[0] - 16 < x < hi[0] + 16 and lo[1] - 16 < y < hi[1] + 16])


def walk(lo, hi, z, step=112):
    """A grid of path nodes over a floor, none inside or against a block."""
    spans = []
    for a, b in zip(lo, hi):
        n = max(1, round((b - a - 48) / step))
        spans.append([a + 24 + (b - a - 48) * k / n for k in range(n + 1)] if b - a > 96 else [(a + b) / 2])
    for x in spans[0]:
        for y in spans[1]:
            if not blocked(x, y, z):
                node(round(x), round(y), ground(x, y, z))


DOORS = []


def door(name, axis, at, mid, z, wide=56, high=96, look=BARE):
    """An opening through the wall that starts at `at` on `axis`."""
    lo, hi = [0, 0, z], [0, 0, z + high]
    lo[axis], hi[axis] = at, at + WALL
    lo[1 - axis], hi[1 - axis] = mid - wide / 2, mid + wide / 2
    m.room(name, lo, hi, **look)
    DOORS.append((axis, at + WALL / 2, mid, z))


def stairs(name, axis, bottom, top, side, z0, z1, ceil, look=BARE):
    """A flight from `bottom` (at height z0) to `top` (z1) along `axis`; the
    steps are 8 high, which soldiers and players climb without a jump."""
    lo, hi = [0, 0, z0], [0, 0, ceil]
    lo[axis], hi[axis] = min(bottom, top), max(bottom, top)
    lo[1 - axis], hi[1 - axis] = side
    m.room(name, lo, hi, **look)
    n = (z1 - z0) // 8
    for k in range(n):
        a, b = bottom + (top - bottom) * k / n, bottom + (top - bottom) * (k + 1) / n
        slo, shi = [0, 0, z0], [0, 0, z0 + 8 * (k + 1)]
        slo[axis], shi[axis] = min(a, b), max(a, b)
        slo[1 - axis], shi[1 - axis] = side
        m.solid(slo, shi, look['floor'])
        if k % 6 == 3 or k == 0:                               # k = 0: a door at the foot needs this, and 98 of height: one step up, one lift of 18, a man of 72
            at = [0, 0]
            at[axis], at[1 - axis] = (a + b) / 2, sum(side) / 2
            node(*at, shi[2])


def lamp(x, y, z, radius=300, colour='1 0.86 0.62', power=1, model=None):
    m.entity('light', (x, y, z - 14), radius=radius, intensity=power, _color=colour, **{'def': 'light_point_linear'})
    if model:
        m.entity('script_model', (x, y, z), model=model, targetname='lamp')


def prop(model, x, y, z, turn=0, name='prop', solid=None):
    """A converted model. Models placed by script have no body of their own, so
    `solid` (half width, half depth, height) adds an invisible block."""
    m.entity('script_model', (x, y, z), model=model, angles=f'0 {turn} 0', targetname=name)
    if solid:
        w, d, h = solid
        m.solid((x - w, y - d, z), (x + w, y + d, z + h), 'clip')


def man(kind, x, y, z, turn, name, **keys):
    global exported
    exported += 1
    if 'commissar' in kind:
        keys['script_startinghealth'] = '250'                 # _spawner.gsc gives everybody else 150
    # script_forcespawn: without it nobody appears where the player happens to look
    m.entity('actor_' + kind, (x, y, z + 4), angles=f'0 {turn} 0', targetname=name, spawnflags='1', export=exported, script_forcespawn='1', **keys)


def mark(name, x, y, z, turn=0):
    m.entity('script_origin', (x, y, z), targetname=name, angles=f'0 {turn} 0')


def round_of(name, z, *points):
    """The way a guard walks, over and over (maps/_patrol.gsc): x, y and what he does there."""
    for k, (x, y, act) in enumerate(points):
        then = {'script_animation': act} if act else {}
        m.entity('script_origin', (x, y, z), targetname=f'{name}_{k}', target=f'{name}_{(k + 1) % len(points)}', **then)


def use(name, lo, hi, hint):
    # The game lets a player use only what he sees, and it looks at the middle of
    # the trigger. With that inside a block, no key press ever works.
    middle = [(a + b) / 2 for a, b in zip(lo, hi)]
    for slo, shi, _ in m.solids:
        assert not all(a <= v <= b for a, v, b in zip(slo, middle, shi)), f'{name}: its middle {middle} is inside a block'
    m.trigger(name, lo, hi, 'trigger_use', cursorhint='HINT_ACTIVATE', hintstring=hint)


def poster(look, x, y, z, faces, wide=24, high=34):
    """A period poster (tools/propaganda.py) on the wall at x, y; z is its middle
    and `faces` the way it looks: 0 = +x, 90 = +y, 180 = -x, 270 = -y."""
    nx, ny = {0: (1, 0), 90: (0, 1), 180: (-1, 0), 270: (0, -1)}[faces]
    x, y, rx, ry = x + nx * .5, y + ny * .5, -ny * wide / 2, nx * wide / 2      # just off the wall, or the two flicker
    m.sheet((x + rx, y + ry), (x - rx, y - ry), z - high / 2, z + high / 2, 'ger_poster_' + look)


def radio(name, x, y, z, turn):
    """A radio set that plays (radio_on() in _ger.gsc) and that one can switch off."""
    prop('static_berlin_ger_radio', x, y, z, turn, name=name)
    use('trig_' + name, (x - 20, y - 20, z + 4), (x + 20, y + 20, z + 36), 'GER_HINT_RADIO')


def papers(number, x, y, z, turn=0):
    """Something to read for those who look round: hidden_file() in _ger.gsc."""
    prop('zombie_books_open', x, y, z, turn)
    use(f'trig_file_{number}', (x - 18, y - 18, z + 2), (x + 18, y + 18, z + 30), 'GER_HINT_FILE')


def chalk(x, y, z, faces):
    """Keller's own mark on a wall, seen only while time is held back (show_chalk() in _ger.gsc).
    `faces` as for posters."""
    nx, ny = {0: (1, 0), 90: (0, 1), 180: (-1, 0), 270: (0, -1)}[faces]
    m.entity('script_model', (x + nx, y + ny, z), model='ger_mark', angles=f'0 {faces} 0', targetname='chalk')


def hidden_room(axis, at, mid, lo, hi, faces, wall, look=BARE, mark=True):
    """A room behind a wall that gives way: hidden_room() in _ger.gsc. The passage goes
    through the wall that starts at `at` on `axis`; one comes from the side it `faces`.
    `wall` is what the wall is covered with, so that nothing shows. No soldier goes in."""
    z = lo[2]
    door('hidden_door', axis, at, mid, z, wide=56, look=look)
    DOORS.pop()
    m.room('hidden', lo, hi, **look)
    plo, phi, front = [0, 0, z], [0, 0, z + 96], at + WALL if faces in (0, 90) else at
    plo[axis], phi[axis], plo[1 - axis], phi[1 - axis] = at, at + WALL, mid - 28, mid + 28
    m.entity('script_brushmodel', spawnflags='1', targetname='hidden_panel', brushes=[(plo, phi, wall)])
    step = 1 if faces in (0, 90) else -1
    tlo, thi = [0, 0, z + 34], [0, 0, z + 78]
    tlo[axis], thi[axis], tlo[1 - axis], thi[1 - axis] = min(front + step * 2, front + step * 22), max(front + step * 2, front + step * 22), mid - 30, mid + 30
    use('trig_hidden', tlo, thi, 'GER_HINT_HIDDEN')
    if mark:
        chalk(*((front, mid) if axis == 0 else (mid, front)), z + 60, faces)


def door_points():
    for axis, at, mid, z in DOORS:
        # One point in the door and one straight before it on either side: a man who
        # comes at an angle would scrape the frame, and the tool drops that way.
        for off in (0, -44, 44):
            x, y = (at + off, mid) if axis == 0 else (mid, at + off)
            inside = any(r.lo[0] + 16 <= x <= r.hi[0] - 16 and r.lo[1] + 16 <= y <= r.hi[1] - 16 and r.lo[2] <= z < r.hi[2] - 64 for r in m.rooms)
            if off == 0 or inside and not blocked(x, y, z, 14):
                node(x, y, ground(x, y, z))


def cover_points(cover, z):
    """Places to crouch on both sides of low walls, given as x, y, width in x,
    length in y. A wall protects across its length: from men along the other axis."""
    for x, y, w, d in cover:
        for side in (-1, 1):
            if d > w:
                node(x + side * (w / 2 + 20), y, z, 'node_cover_crouch', angles=f'0 {180 if side > 0 else 0} 0', radius=64)
            else:
                node(x, y + side * (d / 2 + 20), z, 'node_cover_crouch', angles=f'0 {270 if side > 0 else 90} 0', radius=64)


def finish(name, start):
    """Check that every room can be reached from `start`, and write the map."""
    lost = m.check(start)
    if lost:
        sys.exit('rooms nobody can reach: ' + ', '.join(lost))
    out = os.path.join(HERE, '..', '..', 'src', 'map_source', name + '.map')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    m.write(out)
    kinds = {}
    for keys, _ in m.entities:
        kinds[keys['classname']] = kinds.get(keys['classname'], 0) + 1
    print(f'{name}: {len(m.rooms)} rooms, {len(m.shell())} shell brushes, {len(m.solids)} blocks, {len(m.entities)} entities')
    print(', '.join(f'{v} {k}' for k, v in sorted(kinds.items(), key=lambda p: -p[1])))
