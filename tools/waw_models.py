# SPDX-License-Identifier: GPL-3.0-or-later
"""waw_models.py - turns World at War's models into CoD4 assets, with CoD4's own
converter.

    python tools/waw_models.py            all, two converters side by side
    python tools/waw_models.py ber1       only what comes from this level

Reads   dump_export/<level>/   the models, as XMODEL_EXPORT (tools/dump.sh)
        dump/<level>/          their materials and pictures
Writes  conv/<level>/   a small game folder with nothing but our assets, so that
                the converter does them in one run and leaves CoD4's own alone;
        game/raw/   what it made of them

World at War's pictures are taken apart again on the way: a normal map keeps x
in its alpha, and the shine's colour and sharpness share one file. The converter
wants plain pictures. The results are the game's files in another form:
never committed, never published.
"""
import glob
import io
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import zipfile
import zlib

import numpy as np
from PIL import Image

import folders

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
GAME = os.path.join(ROOT, 'game')
WAW = os.path.join(folders.WAW, 'main')
LEVEL = sys.argv[1] if len(sys.argv) > 1 else ''
CONV = os.path.join(ROOT, 'conv', LEVEL)
PICS, EXPORTS = os.path.join(CONV, 'texture_assets', 'waw'), os.path.join(CONV, 'model_export', 'waw')

# What the missions use, by the level it was extracted from.
MODELS = {
    'ber1': r'char_ger_wermacht_(body1_[12]|gear[1-4]|helm1|helm_wire1|officercap1|softcap1)'
            r'|char_ger_waffen_head[1-4]_[1-6]'
            r'|char_rus_guard_(body1_[12]|body1_gear[123]_1|commissar|hat|helm1|ushankaup1|ushankadown1|head\w*)'
            r'|weapon_(ger_|rus_)\w+',
    'nazi_zombie_factory': r'zombie_(teleporter_(mainframe_\w+|pad|control_panel|button)|zapper_\w+|difference_engine|beaker_\w+'
                           r'|power_lever|lab_cage|telep_light_\w+|bomb|books_\w+|handheld_radio)'
                           r'|lights_\w+|static_berlin_(ger_radio|metal_desk)|weapon_usa_tesla',
}
HITBOX = r'base_character\\multiPlayer_HitBoxModelChar.XMODEL_EXPORT'


def load(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


# -- pictures ----------------------------------------------------------------
def archives():
    """Where World at War keeps the pictures no level has of its own."""
    where = {}
    for path in sorted(glob.glob(os.path.join(WAW, 'iw_*.iwd'))):
        z = zipfile.ZipFile(path)
        for entry in z.namelist():
            if entry.startswith('images/') and entry.endswith('.iwi'):
                where[entry[7:-4]] = (z, entry)
    return where


def picture(data):
    """The largest level of an IWI 6 file: it is stored last."""
    kind, (w, h) = data[4], struct.unpack('<HH', data[6:10])
    fourcc = {11: b'DXT1', 12: b'DXT3', 13: b'DXT5'}[kind]
    size = ((w + 3) // 4) * ((h + 3) // 4) * (8 if kind == 11 else 16)
    head = struct.pack('<4s7I44x2I4s20x4I4x', b'DDS ', 124, 0x81007, h, w, size, 0, 1, 32, 4, fourcc, 0x1000, 0, 0, 0)
    return Image.open(io.BytesIO(head + data[-size:])).convert('RGBA')


def save(image, name):
    image.save(os.path.join(PICS, name + '.tga'))
    return f'texture_assets\\\\waw\\\\{name}.tga'


def take_apart(name, role, find):
    """Write what the converter needs of one picture; returns {setting: file}."""
    plain = re.sub(r'\W+', '_', name).strip('_')
    if role == 'specularMap' or len(plain) > 33:              # the converter allows 42 letters, ending included
        plain = f'{plain[:26]}_{zlib.crc32(name.encode()) & 0xffff:04x}'
    out = {'colorMap': ['colorMap'], 'normalMap': ['normalMap'], 'specularMap': ['specColorMap', 'cosinePowerMap']}[role]
    files = {k: plain + s for k, s in zip(out, ('_spc', '_cos') if role == 'specularMap' else ('',))}
    if not all(os.path.exists(os.path.join(PICS, f + '.tga')) for f in files.values()):
        image = picture(find(name))
        a = np.asarray(image, dtype=np.float32)
        if role == 'colorMap':
            save(image, plain)
        elif role == 'normalMap':
            x, y = a[..., 3] / 127.5 - 1, a[..., 1] / 127.5 - 1
            z = np.sqrt(np.clip(1 - x * x - y * y, 0, 1))
            save(Image.fromarray(((np.dstack([x, y, z]) + 1) * 127.5).round().astype(np.uint8)), plain)
        else:
            save(image.convert('RGB'), files['specColorMap'])
            save(image.getchannel('A').convert('RGB'), files['cosinePowerMap'])
    return {k: f'texture_assets\\\\waw\\\\{f}.tga' for k, f in files.items()}


# -- settings ----------------------------------------------------------------
def sample(name):
    """All settings of one of CoD4's own example materials."""
    with open(os.path.join(GAME, 'model_export', 'character_arab_regular_sp.gdt'), encoding='latin-1') as f:
        body = re.search(r'"%s" \( "material.gdf" \)\s*\{(.*?)\n\t\}' % name, f.read().replace('\r', ''), re.S).group(1)
    return dict(re.findall(r'"([^"]+)" "([^"]*)"', body))


def material(src, base, find):
    shade = src['techniqueSet']
    out = dict(base, envMapMin='0.1', envMapMax='0.8', colorMap='', normalMap='', specColorMap='', cosinePowerMap='', detailMap='')
    for t in src['textures']:
        role = t.get('name')
        if role in ('colorMap', 'normalMap', 'specularMap') and not t['image'].startswith('$'):
            out.update(take_apart(t['image'], role, find))
    glows = shade.endswith('_sls') or 'unlit' in shade or shade == 'mc_l_sm_t0c0'
    out['materialType'] = 'model unlit' if glows else 'model phong'
    if glows:                                                 # an unlit surface has no shine and no bumps
        out.update(normalMap='', specColorMap='', cosinePowerMap='')
    out['surfaceType'] = 'metal' if re.search(r'metal|weapon|zapper|teleport|engine|light', src['name']) else 'flesh' if 'char' in src['name'] else 'wood'
    if shade.endswith('_add'):
        out['blendFunc'] = 'Add'
    elif re.search(r'_b0c0', shade):
        out['blendFunc'] = 'Blend'
    elif re.search(r'_t0c0', shade) and not glows:
        out.update(alphaTest='GE128', cullFace='None')
    return out


def model(name, info):
    out = {'type': info['type'] if info['type'] in ('rigid', 'animated') else 'animated', 'collisionLOD': 'None'}
    for (file, dist), lod in zip((('filename', 'highLodDist'), ('mediumLod', 'mediumLodDist'), ('lowLod', 'lowLodDist'),
                                  ('lowestLod', 'lowestLodDist')), info['lods']):
        out[file] = 'waw\\\\' + os.path.basename(lod['file'])
        out[dist] = '0' if lod['distance'] > 99999 else f'{lod["distance"]:g}'
    if re.fullmatch(r'char_\w+_body1_[12]|char_rus_guard_commissar', name):
        out['hitBoxModel'] = HITBOX                           # without it bullets pass through him
    if info.get('physPreset') == 'helmet':
        out['physicsPreset'] = 'helmet'
    return out


def write_gdt(entries):
    with open(os.path.join(CONV, 'source_data', 'ger_waw.gdt'), 'w', encoding='latin-1', newline='\r\n') as f:
        f.write('{\n')
        for name, (kind, settings) in entries.items():
            f.write(f'\t"{name}" ( "{kind}.gdf" )\n\t{{\n' + ''.join(f'\t\t"{k}" "{v}"\n' for k, v in settings.items()) + '\t}\n')
        f.write('}\n')


# -- the converter -----------------------------------------------------------
def convert():
    """One run over conv/. The converter waits for a key when something failed,
    so it is stopped as soon as it says that it is done."""
    home = os.path.join(CONV, 'bin')                          # it works on the folder above its own
    p = subprocess.Popen([os.path.join(home, 'converter.exe'), '-nocachedownload', '-nospam', '-y'],
                         cwd=home, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace',
                         creationflags=subprocess.IDLE_PRIORITY_CLASS)     # minutes of work: somebody may be playing
    with open(os.path.join(ROOT, 'lists', f'convert_{LEVEL}.log'), 'w', encoding='utf-8') as log:
        for line in p.stdout:
            log.write(line)
            log.flush()
            if 'Hit key' in line:
                break
    p.kill()
    p.wait()


def prepare():
    """A small game folder for the converter, conv/<level>/."""
    for d in (PICS, EXPORTS, os.path.join(CONV, 'source_data'), os.path.join(CONV, 'raw')):
        os.makedirs(d, exist_ok=True)
    for d in ('deffiles', os.path.join('model_export', 'base_character')):
        shutil.copytree(os.path.join(GAME, d), os.path.join(CONV, d), dirs_exist_ok=True)
    os.makedirs(os.path.join(CONV, 'bin'), exist_ok=True)
    for f in glob.glob(os.path.join(GAME, 'bin', '*.dll')) + glob.glob(os.path.join(GAME, 'bin', 'converter[._]*')):
        shutil.copy2(f, os.path.join(CONV, 'bin'))
    for f in glob.glob(os.path.join(GAME, 'source_data', '*.csv')):
        shutil.copy2(f, os.path.join(CONV, 'source_data'))
    os.makedirs(os.path.join(CONV, 'share', 'main', 'physic'), exist_ok=True)
    shutil.copy2(os.path.join(GAME, 'raw', 'physic', 'helmet'), os.path.join(CONV, 'share', 'main', 'physic'))


def deliver(entries):
    """Copy what the converter made into the game copy; returns what it did not make."""
    made = {kind: os.listdir(d) if os.path.isdir(d) else [] for kind, d in (('xmodel', os.path.join(CONV, 'raw', 'xmodel')), ('material', os.path.join(CONV, 'raw', 'materials')))}
    lost = [n for n, (kind, _) in entries.items() if n not in made[kind]]
    shutil.copytree(os.path.join(CONV, 'raw'), os.path.join(GAME, 'raw'), dirs_exist_ok=True)
    print(f'{LEVEL}: {len(entries) - len(lost)} converted, {len(lost)} not' + (': ' + ', '.join(lost[:20]) if lost else ''))
    return lost


def main(level, wanted):
    prepare()
    shared, base = archives(), sample('mtl_bodies_arab_regular')
    entries, trouble = {}, []
    def find(pic):
        path = os.path.join(ROOT, 'dump', level, 'images', pic + '.iwi')
        if os.path.exists(path):
            return open(path, 'rb').read()
        z, entry = shared[pic]
        return z.read(entry)
    for path in sorted(glob.glob(os.path.join(ROOT, 'dump_export', level, 'xmodel', '*.json'))):
        name = os.path.basename(path)[:-5]
        if not re.fullmatch(wanted, name) or name in entries:
            continue
        info, mats = load(path), {}
        for lod in info['lods'][:4]:
            target = os.path.join(EXPORTS, os.path.basename(lod['file']))
            with open(os.path.join(ROOT, 'dump_export', level, lod['file']), encoding='latin-1') as f:
                text = f.read()
            for m in re.findall(r'^MATERIAL \d+ "([^"]+)"', text, re.M):
                mats[m] = 'ww_' + os.path.basename(m).removeprefix('mtl_')
            if not os.path.exists(target):
                text = re.sub(r'^(MATERIAL \d+ )"([^"]+)"', lambda m: f'{m[1]}"{mats[m[2]]}"', text, flags=re.M)
                with open(target, 'w', encoding='latin-1') as f:
                    f.write(text)
        bad = [m for m in mats if not os.path.exists(os.path.join(ROOT, 'dump', level, 'materials', m + '.json'))]
        if bad:
            trouble.append(f'{name}: no material {", ".join(bad)}')
            continue
        for m, new in mats.items():
            if new not in entries:
                entries[new] = 'material', material(dict(load(os.path.join(ROOT, 'dump', level, 'materials', m + '.json')), name=m), base, find)
        entries[name] = 'xmodel', model(name, info)
    write_gdt(entries)
    print(f'{level}: {len(entries)} settings' + ''.join('\n  left out ' + t for t in trouble), flush=True)
    convert()
    deliver(entries)


if __name__ == '__main__':
    if LEVEL:
        main(LEVEL, MODELS[LEVEL])
    else:
        sys.exit(any([p.wait() for p in [subprocess.Popen([sys.executable, __file__, n]) for n in MODELS]]))
