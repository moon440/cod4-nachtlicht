# SPDX-License-Identifier: GPL-3.0-or-later
"""paths.py - reads the connections between path points out of a built map and
says which points soldiers cannot reach, and where the way there breaks off.

    python tools/paths.py ger_bunker        exit code 1 if a region is cut off

Doors that open during the mission count as open: the tool that connects the
points ignores moving walls marked DYNAMICPATH.
"""
import ast
import math
import os
import re
import struct
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))


def lumps(path):
    with open(path, 'rb') as f:
        b = f.read()
    n, out = struct.unpack('<I', b[8:12])[0], {}
    pos = 12 + 8 * n
    for i in range(n):
        kind, size = struct.unpack('<2I', b[12 + 8 * i:20 + 8 * i])
        out[kind] = b[pos:pos + size]
        pos += (size + 3) & ~3
    return out


def load(mission):
    part = lumps(os.path.join(ROOT, 'game', 'raw', 'maps', mission + '.d3dbsp'))
    entities = re.findall(r'\{[^}]*\}', part[0x27].decode('latin-1'))
    nodes = [tuple(float(v) for v in re.search(r'"origin" "([^"]+)"', e).group(1).split()) for e in entities if '"classname" "node_' in e]
    d, links = part[0x28], []                                # version, number of points, then each point's neighbours
    pos = 6
    for _ in range(struct.unpack('<H', d[4:6])[0]):
        count = struct.unpack('<H', d[pos:pos + 2])[0]
        links.append([struct.unpack('<H', d[pos + 2 + 6 * i:pos + 4 + 6 * i])[0] for i in range(count)])
        pos += 2 + 6 * count
    assert len(links) == len(nodes), (len(links), len(nodes))
    return nodes, links


def reach(start, links):
    seen, todo = {start}, [start]
    while todo:
        for k in links[todo.pop()]:
            if k not in seen:
                seen.add(k)
                todo.append(k)
    return seen


def main(mission):
    nodes, links = load(mission)
    left, groups = set(range(len(nodes))), []
    while left:                                              # islands: points that reach each other
        start = min(left)
        there = reach(start, links)
        island = {k for k in there if start in reach(k, links)}
        groups.append(sorted(island))
        left -= island
    groups.sort(key=len, reverse=True)
    print(f'{len(nodes)} points, {sum(map(len, links))} connections, {len(groups)} islands')
    for g in groups[1:12]:
        near = min(((sum((a - b) ** 2 for a, b in zip(nodes[i], nodes[k])) ** 0.5, i, k) for i in g for k in groups[0]))
        lo, hi = ([f(nodes[i][a] for i in g) for a in range(3)] for f in (min, max))
        print(f'  {len(g)} points within {lo} .. {hi}; nearest: {nodes[near[1]]} to {nodes[near[2]]}, {near[0]:.0f} apart')
    # A map may name places nobody has to walk to, as `APART = [(x, y), ...]`.
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps', mission + '.py'), encoding='utf-8') as f:
        apart = ast.literal_eval((re.findall(r'\bAPART = (\[.*?\])', f.read()) or ['[]'])[0])
    meant = [g for g in groups[1:] if any(math.dist(nodes[i][:2], p) < 200 for i in g for p in apart)]
    if meant:
        print(f'  {len(meant)} of them are meant to be apart')
    return any(len(g) > 1 and g not in meant for g in groups[1:])     # a lone point in a corner harms nobody


if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
