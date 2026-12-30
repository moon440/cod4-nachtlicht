# SPDX-License-Identifier: GPL-3.0-or-later
"""mapkit.py - builds CoD4 .map files from rooms.

A map is described as boxes of AIR (rooms, doorways, stairwells). Everything
within WALL units of air that is not air itself becomes solid. Walls are never
placed by hand, so the map cannot leak, which cod4map would refuse.

    m = Map()
    m.room('conference', (0, 0, 0), (640, 160, 128), floor='..', wall='..', ceil='..')
    m.solid((100, 40, 0), (140, 80, 40), 'some_material')       # a block inside a room
    m.entity('info_player_start', (32, 80, 8), angles='0 0 0')
    m.write('src/maps/ger_bunker.map')

Units are the game's: one unit is one inch, a standing man is about 70 high.
"""
import itertools

WALL = 16            # thickness of the generated shell
CAULK = 'caulk'      # faces nobody can see: not drawn, not lit
SIDES = ((0, -1), (0, 1), (1, -1), (1, 1), (2, -1), (2, 1))    # axis, direction


class Room:
    def __init__(self, name, lo, hi, floor, wall, ceil):
        if any(b <= a for a, b in zip(lo, hi)):
            raise ValueError(f'room {name}: empty box {lo} {hi}')
        self.name, self.lo, self.hi = name, lo, hi
        self.floor, self.wall, self.ceil = floor, wall, ceil

    def facing(self, axis, way):
        """The material a solid shows to this room on its `axis`/`way` side. A
        solid whose top (+z) meets the room is that room's floor."""
        return self.wall if axis < 2 else self.floor if way > 0 else self.ceil


class Map:
    def __init__(self):
        self.rooms, self.solids, self.entities, self.sheets, self.world = [], [], [], [], {}
        self.tiles = []      # ((x, y), (x, y)) cut out of the floor as a surface of its own: one switchable light each

    def room(self, name, lo, hi, floor='concrete', wall='concrete', ceil='concrete'):
        self.rooms.append(Room(name, tuple(lo), tuple(hi), floor, wall, ceil))
        return self.rooms[-1]

    def solid(self, lo, hi, material, **sides):
        """A block standing in a room; `sides` may override top= or bottom=."""
        mats = [material] * 4 + [sides.get('bottom', material), sides.get('top', material)]
        self.solids.append((tuple(lo), tuple(hi), mats))

    def sheet(self, right, left, z0, z1, material):
        """A flat picture on a wall, such as a poster. `right` and `left` are its
        lower corners (x, y) as the reader sees them; that order makes it face him."""
        self.sheets.append((right, left, z0, z1, material))

    def entity(self, classname, origin=None, brushes=(), **keys):
        """`brushes`: (lo, hi, material) boxes, for triggers and script models."""
        if origin is not None:
            keys['origin'] = ' '.join(f'{v:g}' for v in origin)
        boxes = [(lo, hi, [mat] * 6) for lo, hi, mat in brushes]
        self.entities.append(({'classname': classname, **keys}, boxes))

    def trigger(self, name, lo, hi, classname='trigger_multiple', **keys):
        self.entity(classname, brushes=[(lo, hi, 'trigger')], targetname=name, **keys)

    # -- the shell ---------------------------------------------------------
    def shell(self):
        """The solids around the air, as (lo, hi, six materials)."""
        cuts = []
        for a in range(3):
            c = set()
            for r in self.rooms:
                c |= {r.lo[a] - WALL, r.lo[a], r.hi[a], r.hi[a] + WALL}
            if a < 2:
                c |= {t[side][a] for t in self.tiles for side in (0, 1)}
            cuts.append(sorted(c))
        index = [{v: i for i, v in enumerate(c)} for c in cuts]
        size = [len(c) - 1 for c in cuts]

        def cells(lo, hi):
            return itertools.product(*(range(index[a][lo[a]], index[a][hi[a]]) for a in range(3)))

        air, near = {}, set()
        for r in self.rooms:                       # a later room wins where two overlap
            for c in cells(r.lo, r.hi):
                air[c] = r
        for r in self.rooms:                       # corners included: the shell has no slits
            near.update(cells([v - WALL for v in r.lo], [v + WALL for v in r.hi]))

        looks = {}
        for c in near:
            if c in air:
                continue
            look = []
            for a, way in SIDES:
                n = tuple(v + way * (k == a) for k, v in enumerate(c))
                look.append(air[n].facing(a, way) if n in air else CAULK)
            looks[c] = look
            if look[5] != CAULK:                   # a floor: its tile's number keeps it apart in _merge()
                look += [n for n, (lo, hi) in enumerate(self.tiles) if all(lo[a] <= cuts[a][c[a]] < hi[a] for a in (0, 1))]
        return [self._box(cuts, *b) for b in self._merge(looks, size)]

    @staticmethod
    def _merge(looks, size):
        """Join neighbouring cells into the largest boxes whose outer faces all
        keep one material. Fewer brushes: faster to compile and to draw."""
        boxes = [(c, c, look) for c, look in sorted(looks.items())]
        for axis in (0, 1, 2):
            across = [i for i, (a, _) in enumerate(SIDES) if a != axis]
            others = [a for a in range(3) if a != axis]
            boxes.sort(key=lambda b: ([b[0][a] for a in others], b[0][axis]))
            out = []
            for lo, hi, look in boxes:
                if out:
                    plo, phi, plook = out[-1]
                    if (phi[axis] + 1 == lo[axis]
                            and all(plo[a] == lo[a] and phi[a] == hi[a] for a in others)
                            and all(plook[i] == look[i] for i in across) and plook[6:] == look[6:]):
                        joined = list(plook)
                        joined[axis * 2 + 1] = look[axis * 2 + 1]
                        out[-1] = (plo, hi, joined)
                        continue
                out.append((lo, hi, look))
            boxes = out
        return boxes

    @staticmethod
    def _box(cuts, lo, hi, look):
        return (tuple(cuts[a][lo[a]] for a in range(3)),
                tuple(cuts[a][hi[a] + 1] for a in range(3)), look)

    # -- checks ------------------------------------------------------------
    def check(self, start):
        """Every room can be reached from the point `start`; returns the names
        of those that cannot. Rooms connect where their boxes touch or overlap
        by a hole a man can pass (32 wide, 64 high)."""
        def joined(a, b):
            over = [min(a.hi[k], b.hi[k]) - max(a.lo[k], b.lo[k]) for k in range(3)]
            if min(over) < 0:
                return False
            flat = [k for k in range(3) if over[k] == 0]
            if len(flat) > 1:
                return False
            if flat == [2]:
                return over[0] >= 32 and over[1] >= 32
            wide = max(over[k] for k in (0, 1) if k not in flat)
            return wide >= 32 and over[2] >= 64

        inside = [r for r in self.rooms if all(r.lo[k] <= start[k] <= r.hi[k] for k in range(3))]
        seen, todo = set(map(id, inside)), list(inside)
        while todo:
            r = todo.pop()
            for o in self.rooms:
                if id(o) not in seen and joined(r, o):
                    seen.add(id(o))
                    todo.append(o)
        return [r.name for r in self.rooms if id(r) not in seen]

    # -- writing -----------------------------------------------------------
    @staticmethod
    def brush(lo, hi, look, number):
        """One box in cod4map's text: a plane per side, three points each,
        clockwise seen from outside."""
        (x, y, z), (X, Y, Z) = lo, hi
        planes = (
            ((x, y, z), (x, Y, z), (x, y, Z)),        # -x ... each as (p1, p2, p3)
            ((X, Y, z), (X, y, z), (X, Y, Z)),
            ((X, y, z), (x, y, z), (X, y, Z)),
            ((x, Y, z), (X, Y, z), (x, Y, Z)),
            ((x, y, z), (X, y, z), (x, Y, z)),
            ((x, Y, Z), (X, Y, Z), (x, y, Z)),
        )
        out = [f'// brush {number}', '{']
        for pts, mat in zip(planes, look):
            at = ' '.join('( {:g} {:g} {:g} )'.format(*q) for q in pts)
            out.append(f' {at} {mat} 128 128 0 0 0 0 lightmap_gray 16384 16384 0 0 0 0')
        return out + ['}']

    @staticmethod
    def mesh(right, left, z0, z1, material):
        wide = ((right[0] - left[0]) ** 2 + (right[1] - left[1]) ** 2) ** .5
        out = ['{', 'mesh', '{', material, 'lightmap_gray', '2 2 0 8']         # 1024 is once across the picture
        for (x, y), u in ((right, 1024), (left, 0)):
            out += ['('] + [f'v {x:g} {y:g} {z:g} t {u} {v} {u / 1024 * wide / 16:g} {(z1 - z) / 16:g}' for z, v in ((z1, 0), (z0, 1024))] + [')']
        return out + ['}', '}']

    def figure_light(self):
        """Where the compiler works out the light that falls on men and weapons, up to where a
        jump reaches. Without these volumes they are black, or lit by a sun they cannot see."""
        return [(r.lo, (r.hi[0], r.hi[1], min(r.hi[2], r.lo[2] + 208)), ['lightgrid_volume'] * 6) for r in self.rooms]

    def text(self):
        out = ['iwmap 4', '"000_Global" flags  active', '"The Map" flags ']
        world = ({'classname': 'worldspawn', **self.world}, self.shell() + self.solids + self.figure_light())
        for n, (keys, boxes) in enumerate([world] + self.entities):
            out += [f'// entity {n}', '{'] + [f'"{k}" "{v}"' for k, v in keys.items()]
            for i, b in enumerate(boxes):
                out += self.brush(*b, i)
            if n == 0:
                out += [line for s in self.sheets for line in self.mesh(*s)]
            out.append('}')
        return '\n'.join(out) + '\n'

    def write(self, path):
        with open(path, 'w', newline='\r\n') as f:
            f.write(self.text())


def outward(pts):
    """The direction a face's three points look, by cod4map's rule."""
    a, b, c = pts
    u, v = [a[k] - b[k] for k in range(3)], [c[k] - b[k] for k in range(3)]
    return [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]


def selftest():
    """The properties the maps rely on, checked on two rooms and a doorway."""
    m = Map()
    m.room('a', (0, 0, 0), (256, 256, 128), 'floor_a', 'wall_a', 'ceil_a')
    m.room('door', (256, 96, 0), (272, 160, 96), 'floor_d', 'wall_d', 'ceil_d')
    m.room('b', (272, 0, 0), (512, 256, 128), 'floor_b', 'wall_b', 'ceil_b')
    shell = m.shell()

    def filled(p):
        return sum(all(lo[k] < p[k] < hi[k] for k in range(3)) for lo, hi, _ in shell)
    lo, hi = (-12, -12, -12), (524, 268, 140)
    for p in itertools.product(*(range(lo[k], hi[k] + 1, 8) for k in range(3))):
        air = any(all(r.lo[k] < p[k] < r.hi[k] for k in range(3)) for r in m.rooms)
        assert filled(p) == (0 if air else 1), (p, air, filled(p))
    assert m.check((10, 10, 10)) == []
    m.room('lost', (2000, 0, 0), (2100, 100, 100))
    assert m.check((10, 10, 10)) == ['lost']
    box = Map.brush((0, 0, 0), (1, 2, 3), ['m'] * 6, 0)[2:-1]
    for line, (axis, way) in zip(box, SIDES):
        pts = [[float(v) for v in part.split(')')[0].split()] for part in line.split('(')[1:4]]
        n = outward(pts)
        assert n[axis] * way > 0 and all(n[k] == 0 for k in range(3) if k != axis), (line, n)
    print(f'mapkit: ok, {len(shell)} brushes for two rooms and a door')


if __name__ == '__main__':
    selftest()
