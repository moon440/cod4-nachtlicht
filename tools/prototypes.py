# SPDX-License-Identifier: GPL-3.0-or-later
"""prototypes.py - the A4 (V-2), the Blitzgewehr, the MG42, the disc, the chalk mark.

    python tools/prototypes.py          (a few seconds; only after a change here)

The rocket is made from its real measurements: 14 m long, 1.65 m thick, 3.56 m across
the fins; one unit is an inch. The black and white quarters are the paint of the test
rounds, which let the crews see one turn. Its origin is under the nozzle.

The Blitzgewehr never existed. It is World at War's Tesla gun (tools/waw_models.py
converts it) with the handling of CoD4's own StG 44: BLITZ lists what differs. The
lightning itself is blitzgewehr() in _ger.gsc; its flashes are the effect ger/bolt.
Everything goes into game/raw, with CoD4's own converter.
"""
import glob
import math
import folders
import os
import re
import subprocess
import sys
import zipfile

sys.argv = [sys.argv[0], 'prototypes']                        # the converter's own working folder, conv/prototypes
import numpy as np                                            # noqa: E402
from PIL import Image, ImageDraw                              # noqa: E402

import waw_models as waw                                      # noqa: E402

LENGTH, BODY, FIN = 551, 32.5, 70
SIDES = 24
# The flying disc of the legend, 12 m across: height, radius. Nothing real stands behind it.
DISC = [(0, 44), (5, 110), (22, 200), (37, 236), (44, 236), (58, 200), (71, 122), (77, 86), (102, 72), (117, 44), (123, 1)]
VALVE = [(0, 3), (9, 3), (10, 12), (8.5, 13.5), (9, 15.5), (11, 16.5), (13, 15.5), (13.5, 13.5), (12, 12), (12.5, 4), (15, 3), (15.5, .5)]
# height, radius: the tail, the long middle, and the nose as a curve
PROFILE = [(0, 21), (12, 23), (60, 28), (110, 31.5), (160, BODY), (330, BODY)]
PROFILE += [(330 + 221 * t, BODY * (1 - t ** 1.75)) for t in (.15, .3, .45, .6, .72, .83, .92, .97, 1)]


def turned(profile, wide, sides=SIDES):
    """A body turned on a lathe, from (height, radius) pairs, rising. (corner, normal, picture
    place) three at a time, seen from outside; it takes the left `wide` part of the picture."""
    out, along = [], [0]
    for (h0, r0), (h1, r1) in zip(profile, profile[1:]):
        along.append(along[-1] + math.hypot(h1 - h0, r1 - r0))

    def ring(i, k, slope):
        (h, r), turn = profile[i], 2 * math.pi * k / sides
        n = (math.cos(turn) * math.cos(slope), math.sin(turn) * math.cos(slope), math.sin(slope))
        return (r * math.cos(turn), r * math.sin(turn), h), n, (k / sides * wide, 1 - along[i] / along[-1])
    for i, ((h0, r0), (h1, r1)) in enumerate(zip(profile, profile[1:])):
        slope = math.atan2(r0 - r1, h1 - h0)
        for k in range(sides):
            a, b, c, d = ring(i, k, slope), ring(i, k + 1, slope), ring(i + 1, k + 1, slope), ring(i + 1, k, slope)
            out.extend((a, b, c, a, c, d))
    foot, radius = profile[0]
    for k in range(sides):                                    # the dark hole underneath
        a, b = 2 * math.pi * k / sides, 2 * math.pi * (k + 1) / sides
        out.extend((p, (0, 0, -1), (.98, .98)) for p in ((radius * math.cos(b), radius * math.sin(b), foot), (radius * math.cos(a), radius * math.sin(a), foot), (0, 0, foot + 6)))
    return out


def rocket_shape():
    out = turned(PROFILE, .75)

    def quad(a, b, c, d):
        out.extend((a, b, c, a, c, d))
    for k in range(4):
        turn = math.pi / 2 * k
        ax, side = (math.cos(turn), math.sin(turn)), (-math.sin(turn), math.cos(turn))
        shape = [(20, 4), (FIN, 0), (FIN, 78), (28, 172)]     # out from the middle, height
        for way in (1, -1):
            at = [((r * ax[0] + side[0] * 2.2 * way, r * ax[1] + side[1] * 2.2 * way, h), (side[0] * way, side[1] * way, 0),
                   (.77 + (r - 20) / 50 * .2 if k % 2 else .77 + (r - 20) / 50 * .2, (.02 if k % 2 else .5) + (1 - h / 172) * .44)) for r, h in shape]
            quad(*(at if way < 0 else at[::-1]))
        for (r0, h0), (r1, h1) in zip(shape[:3], shape[1:]):  # its edges
            nx = (h1 - h0, r0 - r1)
            size = math.hypot(*nx) or 1
            n = (nx[0] / size * ax[0], nx[0] / size * ax[1], nx[1] / size)
            p = [((r * ax[0] + side[0] * 2.2 * w, r * ax[1] + side[1] * 2.2 * w, h), n, (.98, .5)) for r, h, w in
                 ((r0, h0, -1), (r0, h0, 1), (r1, h1, 1), (r1, h1, -1))]
            quad(*p)
    return out


def valve_shape():
    """A hand wheel on its stem. The lathe builds upwards, the wheel looks along x so that a script can turn it."""
    return [((z, y, -x), (nz, ny, -nx), uv) for (x, y, z), (nx, ny, nz), uv in turned(VALVE, 1)]


def write_model(name, points):
    lines = ['MODEL', 'VERSION 6', '', 'NUMBONES 2', 'BONE 0 -1 "tag_origin"', 'BONE 1 0 "tag_nozzle"', '']
    for i in range(2):
        lines += [f'BONE {i}', 'OFFSET 0.000000, 0.000000, 0.000000', 'SCALE 1.000000, 1.000000, 1.000000',
                  'X 1.000000, 0.000000, 0.000000', 'Y 0.000000, 1.000000, 0.000000', 'Z 0.000000, 0.000000, 1.000000', '']
    lines += [f'NUMVERTS {len(points)}']
    for i, (p, _, _) in enumerate(points):
        lines += [f'VERT {i}', 'OFFSET %.6f, %.6f, %.6f' % p, 'BONES 1', 'BONE 0 1.000000', '']
    lines += [f'NUMFACES {len(points) // 3}']
    for i in range(0, len(points), 3):
        a, b, c = points[i:i + 3]
        # The converter wants the corners the other way round than one draws them on paper.
        lines += ['TRI 0 0 0 0']
        for j, (p, n, uv) in ((i, a), (i + 2, c), (i + 1, b)):
            lines += [f'VERT {j}', 'NORMAL %.6f %.6f %.6f' % n, 'COLOR 1.000000 1.000000 1.000000 1.000000', 'UV 1 %.6f %.6f' % uv]
        lines += ['']
    lines += ['NUMOBJECTS 1', f'OBJECT 0 "{name}"', '', 'NUMMATERIALS 1', f'MATERIAL 0 "{name}_paint" "Phong" "{name}.tga"',
              'COLOR 0.000000 0.000000 0.000000 1.000000', 'TRANSPARENCY 0.000000 0.000000 0.000000 1.000000',
              'AMBIENTCOLOR 0.000000 0.000000 0.000000 1.000000', 'INCANDESCENCE 0.000000 0.000000 0.000000 1.000000',
              'COEFFS 0.800000 0.000000', 'GLOW 0.000000 0', 'REFRACTIVE 6 1.000000', 'SPECULARCOLOR -1.000000 -1.000000 -1.000000 1.000000',
              'REFLECTIVECOLOR -1.000000 -1.000000 -1.000000 1.000000', 'REFLECTIVE -1 -1.000000', 'BLINN -1.000000 -1.000000', 'PHONG -1.000000', '']
    with open(os.path.join(waw.EXPORTS, name + '_lod0.xmodel_export'), 'w', newline='\r\n') as f:
        f.write('\n'.join(lines))
    print(name, len(points) // 3, 'triangles')


def rocket_paint():
    """The skin: three quarters of the picture go once round the body, the rest is fins."""
    w, h = 512, 1024
    image = Image.new('RGB', (w, h), (206, 204, 194))
    d = ImageDraw.Draw(image)
    black, quarter = (30, 30, 32), int(w * .75) / 4
    bands = [(0, 90, 0), (90, 400, 1), (400, 610, 0), (610, 860, 1), (860, 1024, 0)]      # which quarters are black, by height
    for y0, y1, odd in bands:
        for k in range(4):
            if k % 2 == odd:
                d.rectangle([k * quarter, y0, (k + 1) * quarter, y1], fill=black)
    d.rectangle([w * .76, 0, w, h * .48], fill=black)
    d.rectangle([w * .97, h * .48, w, h * .52], fill=(120, 120, 116))
    d.rectangle([w * .97, h * .95, w, h], fill=(8, 8, 8))
    for y in (92, 250, 400, 505, 610, 735, 860):              # the seams of its sections, with rivets
        d.line([0, y, w * .75, y], fill=(96, 96, 92), width=2)
        for x in range(4, int(w * .75), 9):
            d.point([x, y - 4], fill=(110, 110, 106))
    return worn(image)


def disc_paint():
    """Bare steel in plates; the rim and the ring of windows are dark."""
    w, h = 1024, 512
    image = Image.new('RGB', (w, h), (118, 122, 126))
    d = ImageDraw.Draw(image)
    for y0, y1, colour in ((258, 268, (40, 42, 46)), (52, 80, (26, 30, 36))):
        d.rectangle([0, y0, w, y1], fill=colour)
    for x in range(0, w, 64):
        d.line([x, 0, x, h], fill=(70, 73, 78), width=2)
        d.rectangle([x + 14, 58, x + 44, 74], fill=(190, 170, 110))
    for y in (110, 180, 340, 420):
        d.line([0, y, w, y], fill=(70, 73, 78), width=2)
        for x in range(4, w, 10):
            d.point([x, y - 5], fill=(60, 62, 66))
    d.rectangle([w * .97, h * .95, w, h], fill=(8, 8, 8))
    return worn(image)


def valve_paint():
    """Red, with the gaps between its spokes painted dark: from two steps away they look open."""
    w, h = 512, 512
    image = Image.new('RGB', (w, h), (150, 28, 22))
    d = ImageDraw.Draw(image)
    along = [0]
    for (h0, r0), (h1, r1) in zip(VALVE, VALVE[1:]):
        along.append(along[-1] + math.hypot(h1 - h0, r1 - r0))
    for part in (1, 8):                                       # the flat faces, back and front
        top, foot = (h * (1 - along[i] / along[-1]) for i in (part + 1, part))
        for k in range(5):
            d.rectangle([(k + .14) * w / 5, top + 5, (k + .86) * w / 5, foot - 5], fill=(14, 13, 13))
    d.rectangle([w * .97, h * .95, w, h], fill=(8, 8, 8))
    return worn(image)


def mark_paint():
    """A K in chalk with a ring round it. Black adds nothing to the wall behind it."""
    image = Image.new('RGB', (256, 256))
    d = ImageDraw.Draw(image)
    chalk = (150, 190, 215)
    d.arc([22, 18, 236, 238], 10, 352, fill=chalk, width=9)
    for a, b in (((96, 62), (92, 196)), ((172, 66), (98, 138)), ((116, 124), (178, 192))):
        d.line([a, b], fill=chalk, width=15)
    grain = np.random.default_rng(7).random((256, 256, 1))             # chalk skips over a rough wall
    return Image.fromarray((np.asarray(image) * np.where(grain > .28, 1, .25)).astype(np.uint8))


def mark_shape(half=15):
    corners = [((0, y, z), (1, 0, 0), ((y + half) / (2 * half), (half - z) / (2 * half))) for y, z in ((-half, -half), (half, -half), (half, half), (-half, half))]
    a, b, c, d = corners
    return [a, b, c, a, c, d]


def worn(image):
    """No paint is even: soft blotches."""
    w, h = image.size
    a = np.asarray(image, dtype=np.float32)
    noise = np.random.default_rng(4).normal(0, 1, (h // 8, w // 8))
    soft = np.asarray(Image.fromarray(noise.astype(np.float32)).resize((w, h), Image.BICUBIC))
    return Image.fromarray(np.clip(a * (.93 + soft[..., None] * .05), 0, 255).astype(np.uint8))


RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'game', 'raw')
WAW = folders.WAW + '/main'
FFMPEG = folders.FFMPEG

# Few shots, each worth a room: no weapon to spray with.
BLITZ = {
    'displayName': 'GER_BLITZGEWEHR', 'fireType': 'Single Shot', 'fireTime': '0.9', 'damage': '250', 'minDamage': '250', 'playerDamage': '100',
    'ammoName': 'ger_blitz', 'clipName': 'ger_blitz', 'clipSize': '4', 'maxAmmo': '16', 'startAmmo': '12', 'dropAmmoMin': '8', 'dropAmmoMax': '8',
    'gunModel': 'viewmodel_usa_tesla_gun', 'worldModel': 'weapon_usa_tesla', 'viewShellEjectEffect': '', 'worldShellEjectEffect': '',
    'viewFlashEffect': 'ger/bolt', 'worldFlashEffect': 'ger/bolt', 'fireSound': 'ger_blitz_fire', 'fireSoundPlayer': 'ger_blitz_fire',
}

# CoD4's MG42 on its stand wants a script for a soldier behind it ("cannot spawn turret
# which has a script"), and an icon nobody shipped. This one is for the player only.
QUIET = {'displayName': 'GER_QUIET_PISTOL', 'damage': '160'}                  # one hit is enough, up to 384 units
ROCKET = {'projectileSpeed': '1500', 'explosionRadius': '190', 'explosionInnerDamage': '60', 'explosionOuterDamage': '15'}
MG42 = {'script': '', 'hudIcon': 'hud_icon_m249saw_mounted', 'killIcon': 'hud_icon_m249saw_mounted', 'fireTime': '0.05'}


def write(relative, data):
    path = os.path.join(RAW, relative)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as f:
        f.write(data)


def weapon(name, base, changes):
    with zipfile.ZipFile(os.path.join(RAW, '..', 'main', 'iw_11.iwd')) as z:
        parts = z.read('weapons/sp/' + base).decode('latin-1').split('\\')
    for i in range(1, len(parts) - 1, 2):
        parts[i + 1] = changes.get(parts[i], parts[i + 1])
    missing = set(changes) - set(parts[1::2])
    assert not missing, f'{base} has no {missing}'
    write('weapons/sp/' + name, '\\'.join(parts).encode('latin-1'))


def bolt():
    """One flash of the lightning: the glow of CoD4's power line sparks, alone, small,
    standing still and blue."""
    with open(os.path.join(RAW, 'fx', 'explosions', 'powerlines_a.efx'), encoding='latin-1', newline='') as f:
        text = f.read().replace('\r', '')
    glow = next(e for e in re.findall(r'^\{\n.*?^\}\n', text, re.M | re.S) if 'name "glow"' in e)
    for old, new in ((r'lifeSpanMsec 50 0', 'lifeSpanMsec 180 120'), (r'(spawnOrg[XYZ]) .*;', r'\1 0 0;'), (r'velGraph0X 200', 'velGraph0X 0'),
                     (r'sizeGraph0 250', 'sizeGraph0 24'), (r'0 0\.72549 1 0\.917647', '0 0.6 0.85 1'),
                     (r'0\.520349 0 0\.623529 1', '0.52 0.35 0.65 1'), (r'0 0\.488038', '0 1')):
        glow, n = re.subn(old, new, glow)
        assert n, f'the glow has no {old}'
    write('fx/ger/bolt.efx', ('iwfx 2\n\n' + glow).replace('\n', '\r\n').encode('latin-1'))


def sounds():
    """The arcs of World at War's electric traps, as the converter for CoD4 wants them."""
    want = {'asylum/switch/arc/arc_00.wav': 'blitz_fire', 'asylum/traps/zom_arc/zom_arc_00.wav': 'blitz_hit'}
    for path in glob.glob(WAW + '/*.iwd'):
        with zipfile.ZipFile(path) as z:
            for name in z.namelist():
                for tail in [t for t in want if name.endswith(t)]:
                    out = os.path.join(RAW, 'sound', 'ger', want.pop(tail) + '.wav')
                    subprocess.run([FFMPEG, '-v', 'error', '-y', '-i', '-', '-ac', '1', '-ar', '22050', '-c:a', 'pcm_s16le', out], input=z.read(name), check=True)
    assert not want, want


def models():
    waw.prepare()
    entries = {}
    for name, shape, paint in (('ger_v2', rocket_shape(), rocket_paint()), ('ger_disc', turned(DISC, 1, 40), disc_paint()), ('ger_mark', mark_shape(), mark_paint()),
                               ('ger_valve', valve_shape(), valve_paint())):
        write_model(name, shape)
        entries[name + '_paint'] = ('material', dict(waw.sample('mtl_bodies_arab_regular'), materialType='model phong', surfaceType='metal',
                                                     colorMap=waw.save(paint, name), normalMap='', specColorMap='', cosinePowerMap='', detailMap=''))
        entries[name] = ('xmodel', {'type': 'rigid', 'collisionLOD': 'None', 'filename': f'waw\\\\{name}_lod0.xmodel_export', 'highLodDist': '0'})
    entries['ger_mark_paint'][1].update(materialType='model unlit', blendFunc='Add')     # it glows by itself
    waw.write_gdt(entries)
    waw.convert()
    return waw.deliver(entries)


if __name__ == '__main__':
    weapon('ger_blitz', 'mp44', BLITZ)
    weapon('ger_mg42', 'mg42_bipod_stand', MG42)
    weapon('ger_quiet', 'usp_silencer', QUIET)
    weapon('ger_rocket', 'rpg', ROCKET)                                # the trucks on the ice, against the disc
    bolt()
    sounds()
    sys.exit(bool(models()))
