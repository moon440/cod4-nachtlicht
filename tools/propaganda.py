# SPDX-License-Identifier: GPL-3.0-or-later
"""propaganda.py - the period posters, marches and recordings, made ready for CoD4.

    python tools/propaganda.py          (half a minute; only after a change here)

Reads   dl/archive/     what was fetched from archives, see README.md
        World at War    its poster pictures, straight from the installed game
Writes  game/raw/materials, images      ger_poster_*, hung with poster() of pieces.py
        game/raw/sound/ger              as an old radio sounds: one channel, no lows, no highs

The results are not published; only this list of what goes where is ours.
"""
import os
import subprocess
import sys

sys.argv = [sys.argv[0], 'posters']                           # the converter's own working folder, conv/posters
import numpy as np                                            # noqa: E402
from PIL import Image                                         # noqa: E402

import waw_models as waw                                      # noqa: E402
from folders import FFMPEG                                    # noqa: E402

ARCHIVE = os.path.join(waw.ROOT, 'dl', 'archive')
SOUNDS = os.path.join(waw.GAME, 'raw', 'sound', 'ger')

# name: (file, part of it to use or None, width and height of the game's picture)
POSTERS = {
    'feind': ('feind.jpg', None, (512, 512)),                 # "Feind hört mit!", about 1943
    'kohlenklau': ('kohlenklau.jpg', None, (512, 512)),       # the coal thief, 1943
    'raeder': ('raeder.jpg', (18, 668, 942, 800), (512, 64)),  # the slogan as the Reichsbahn printed it, June 1942
    'jugend': ('decal_german_propaganda1_c', None, (256, 256)),
    'herberge': ('decal_german_propaganda3_c', None, (128, 128)),    # "Baut Jugendherbergen und Heime", 1930s
    'muetter': ('decal_german_propaganda7_c', None, (128, 256)),     # "Mütter kämpft für eure Kinder!", 1945
    'opfern': ('decal_german_propaganda8_c', None, (256, 256)),      # winter relief, "Nicht spenden, opfern!"
    'wehrmacht': ('decal_german_propaganda_c', None, (256, 256)),    # Tag der Wehrmacht, 17 March 1940
}
# name: the parts one after the other, each (file, first second, last second)
MARCH = 'anker.ogg', 0, 205                                    # Alte Kameraden, the Anker orchestra's record
RECORDINGS = {
    'koeniggraetzer': [('koeniggraetzer.ogg', 0, 168)],       # Königgrätzer Marsch, Berlin, 24 May 1939
    'alte_kameraden': [MARCH],
    # World at War's announcer, an actor: nothing and nobody can stop our forces, do not listen to the enemy.
    'announcer': [('waw/speech_01.wav', 0, 22.6), ('waw/static_00.wav', 0, 2), MARCH],
    # 18 February 1943: "Wollt ihr den totalen Krieg?", the crowd, "Wollt ihr ihn, wenn nötig, totaler und radikaler,
    # als wir ihn uns heute überhaupt erst vorstellen können?" Nothing else of it is used.
    'sportpalast': [('sportpalast2.oga', 2584.4, 2632.3), ('waw/static_00.wav', 0, 4)],
}


def sheet(file, part, size, shared):
    """One poster as a picture with worn edges, paper-dull instead of screen-bright."""
    if file.endswith('.jpg'):
        image = Image.open(os.path.join(ARCHIVE, file)).convert('RGB').crop(part)
        a = np.asarray(image, dtype=np.float32)
        light = a.mean(axis=2, keepdims=True)
        glare = np.clip((light - 175) / 80, 0, 1) if file == 'feind.jpg' else 0      # the museum's lamp in the glass
        a = a * (1 - glare) + np.float32([176, 140, 96]) * glare
        image = Image.fromarray((a * .82).astype(np.uint8)).convert('RGBA')
    else:
        z, entry = shared[file]
        image = waw.picture(z.read(entry)).convert('RGBA')
    return image.resize(size, Image.LANCZOS)


def posters():
    waw.prepare()
    shared, base, entries = waw.archives(), waw.sample('mtl_bodies_arab_regular'), {}
    for name, (file, part, size) in POSTERS.items():
        picture = waw.save(sheet(file, part, size, shared), 'ger_' + name)
        entries['ger_poster_' + name] = 'material', dict(
            base, materialType='world phong', surfaceType='paper', colorMap=picture, normalMap='', specColorMap='', cosinePowerMap='',
            detailMap='', alphaTest='GE128', tileColor='no tile')
    waw.write_gdt(entries)
    waw.convert()
    return waw.deliver(entries)


def recordings():
    os.makedirs(SOUNDS, exist_ok=True)
    for name, parts in RECORDINGS.items():
        files = [w for file, start, end in parts for w in ('-ss', str(start), '-to', str(end), '-i', os.path.join(ARCHIVE, file))]
        same = ''.join(f'[{i}:a]aformat=sample_rates=22050:channel_layouts=mono,loudnorm=I=-18[p{i}];' for i in range(len(parts)))
        subprocess.run([FFMPEG, '-v', 'error', '-y', *files, '-filter_complex',
                        same + ''.join(f'[p{i}]' for i in range(len(parts))) + f'concat=n={len(parts)}:v=0:a=1,'
                        'highpass=f=280,lowpass=f=3400,dynaudnorm=f=250:g=15:m=6,volume=0.9', '-ac', '1', '-ar', '11025',
                        '-c:a', 'pcm_s16le', '-map_metadata', '-1', '-fflags', '+bitexact', os.path.join(SOUNDS, name + '.wav')], check=True)
        print(name, os.path.getsize(os.path.join(SOUNDS, name + '.wav')) // 1024, 'KB')


if __name__ == '__main__':
    recordings()
    sys.exit(bool(posters()))
