# SPDX-License-Identifier: GPL-3.0-or-later
"""ger_tunguska.py - mission 5, "Tunguska, Siberia, October 1929".

    python tools/maps/ger_tunguska.py        writes src/map_source/ger_tunguska.map

What is real: on 30 June 1908 something burst over this forest and laid the trees flat,
all pointing away from one spot, where stripped trunks were left standing. In 1929 Leonid
Kulik's expedition drained a bog hole there, the Suslov crater, looking for a meteorite,
and found an old tree stump. The soldiers' outpost, the pit and the machine in it are ours.

This one is about light. Where no lamp burns the guards see half as far, and a lamp can be
shot out; whoever stands near goes to look (light_and_dark() in _ger_sneak.gsc).

Plan (north up, not to scale):

  [ FALLEN FOREST  | palisade |  OUTPOST: hut, fire, big tent  ]>stair>[ PIT: their machine ]
    z 0  START                                                        ledge -224, floor -440
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pieces import *                                                  # noqa: E402,F403

LEDGE, DEEP = -224, -440
SKY, GROUND, SNOW, ROCK, PLANK = 'sky_cargo', 'ch_ground_dirt02', 'ch_ground_snowclean_1', 'jeepride_rockwall_01', 'ch_woodplank01'
OUTSIDE = dict(floor=SNOW, wall=SKY, ceil=SKY)
MINE = dict(floor='ch_ground_gravel01', wall=PLANK, ceil=PLANK)
CAGE = 'lights_cagelight_wht_on'
m.world = {
    'ambient': '0.035', '_color': '0.55 0.68 1', 'diffusefraction': '0.5', 'contrastGain': '.2',
    'sundirection': '-42 215 0', 'sunlight': '.22', 'suncolor': '0.6 0.74 1',      # a moon
    'sundiffusecolor': '0.35 0.45 0.7', 'sunRadiosity': '1', 'sunIsPrimaryLight': '0',      # only one light a script can switch may reach a surface
}


def rock(lo, hi):
    m.solid(lo, hi, ROCK, top=SNOW)


def box(x, y, w, d, h, z=0, look=PLANK, top=PLANK):
    m.solid((x - w / 2, y - d / 2, z), (x + w / 2, y + d / 2, z + h), look, top=top)


lamps_made = 0


def outpost_lamp(x, y, z=0, arm=-16):                                   # the post behind the bulb, seen from the west
    """A post with a bulb that can be shot out: the glass a bullet has to hit, the lamp, its light.
    A script finds and switches a light only with spawnflags 5 (PRIMARY_OMNI, PRIMARY_SCRIPTABLE), a
    target and a cone for the shadows. Only one may reach a surface, or the rest is baked in and
    stays: so each has its own tile of the floor, and they stand 590 apart or more in x or in y."""
    global lamps_made
    lamps_made += 1
    n = lamps_made
    box(x - arm, y, 7, 7, 124, z)
    m.solid((min(x - arm, x), y - 2, z + 118), (max(x - arm, x) + 4, y + 2, z + 122), PLANK)
    m.trigger('lamp_glass', (x - 13, y - 13, z + 92), (x + 13, y + 13, z + 122), classname='trigger_damage', target=f'outpost_lamp_{n}')
    m.entity('script_model', (x, y, z + 118), model=CAGE, targetname=f'outpost_lamp_{n}', target=f'outpost_light_{n}')
    m.entity('light', (x, y, z + 92), spawnflags=5, radius=310, intensity=1.7, _color='1 0.78 0.45', targetname=f'outpost_light_{n}',
             target=f'outpost_ground_{n}', fov_outer=120, fov_inner=60, exponent=1, **{'def': 'light_point_linear'})
    m.entity('info_null', (x, y, z + 2), targetname=f'outpost_ground_{n}')
    m.tiles.append(((x - 295, y - 295), (x + 295, y + 295)))


# -- the forest and the outpost: one field under one sky -----------------------------------
m.room('taiga', (-3400, -1100, 0), (1484, 1100, 900), **OUTSIDE)
for k, (x, h) in enumerate(((-3150, 210), (-2650, 160), (-2150, 240), (-1650, 170), (-1150, 220), (-650, 180), (-150, 250), (350, 190), (850, 260), (1290, 330))):
    rock((x - 250, 1040, 0), (min(x + 250, 1484), 1100, h))
    rock((x - 250, -1100, 0), (min(x + 250, 1484), -1040, h + 40 * (k % 3) - 30))
rock((-3400, -1040, 0), (-3340, 1040, 230))
rock((1410, -1040, 0), (1484, -64, 400))                              # the bank the stair goes into
rock((1410, 64, 0), (1484, 1040, 360))
rock((1410, -64, 124), (1484, 64, 380))

# The trunks lie side by side, all along y, as if combed. Three make a wall one can crouch behind.
FOREST = [(-3000, -330), (-2900, 230), (-2690, -640), (-2620, 40), (-2560, 640), (-2480, -330), (-2120, -470), (-2080, 60), (-2060, 560),
          (-1900, -160), (-1880, 330), (-1560, -480), (-1560, 90), (-1500, 640), (-1300, -260), (-1280, 340)]
OUTPOST = [(-740, -400), (-720, 330), (-560, 40), (-240, 440), (-180, -60), (40, -330), (420, 380), (500, 90), (560, -300), (850, 340), (880, -120), (1130, 230), (1130, -330)]
for k, (x, y) in enumerate(FOREST + OUTPOST):
    box(x, y, 40, 188, 40)
    for dx, z, kind in ((-12, 12, 'a'), (12, 12, 'b'), (0, 33, 'cd'[k % 2])):
        prop('com_woodlog_24_192_' + kind, x + dx, y + 4 * (k % 3), z)
LOGS = [(x, y, 40, 188) for x, y in FOREST + OUTPOST]
for k, (x, y) in enumerate(((-3080, 760), (-2800, -860), (-2380, 860), (-2300, -760), (-1960, -800), (-1700, 780), (-1420, -780), (-1130, 860), (-2760, 420), (-1720, -330),
                            (-1420, 230), (-400, 860), (240, -960), (900, 860), (1200, -760))):
    prop('foliage_dead_pine_' + ('xl', 'lg')[k % 2], x, y, 0, 53 * k, name='tree', solid=(12, 12, 220))
for x, y in ((-2960, -760), (-2220, 270), (-1780, -640), (-1200, 640)):
    prop('foliage_red_pine_stump_xl', x, y, 0, 31, name='tree', solid=(20, 20, 40))

# What he came in. It will not fly again.
m.entity('script_model', (-3130, 470, 44), model='ger_disc', angles='9 40 14', targetname='prop')
m.solid((-3270, 340, 0), (-2990, 600, 70), 'clip')

# The palisade: the gate under a lamp, a gate nobody lit, and boards that do not reach the ground.
for y0, y1 in ((-1040, -770), (-690, -60), (60, 560), (640, 1040)):
    m.solid((-906, y0, 0), (-894, y1, 112), PLANK)
m.solid((-906, -770, 56), (-894, -690, 112), PLANK)
DOORS.extend([(0, -900, 0, 0), (0, -900, 600, 0)])

# The commander's hut: doors to the west and to the south.
m.solid((100, 560, 0), (112, 650, 112), PLANK)
m.solid((100, 710, 0), (112, 800, 112), PLANK)
m.solid((100, 650, 96), (112, 710, 112), PLANK)
m.solid((340, 560, 0), (352, 800, 112), PLANK)
m.solid((112, 788, 0), (340, 800, 112), PLANK)
m.solid((112, 560, 0), (250, 572, 112), PLANK)
m.solid((310, 560, 0), (340, 572, 112), PLANK)
m.solid((250, 560, 96), (310, 572, 112), PLANK)
m.solid((88, 548, 112), (364, 812, 124), PLANK, top=SNOW)
DOORS.extend([(0, 106, 680, 0), (1, 566, 280, 0)])
box(190, 764, 90, 40, 34)
prop('zombie_books_open', 190, 762, 34, 90)
use('trig_log', (168, 740, 36), (212, 780, 66), 'GER_TUNGUSKA_HINT_LOG')
prop('com_bedroll', 312, 740, 0, 0)
lamp(222, 676, 108, 230, '1 0.75 0.45', .8, CAGE)
papers(1, 128, 588, 0, 30)

# The men's fire, and the big tent behind it.
FIRE = (-420, -220)
prop('ch_campfire_rack', *FIRE, 0, 20)
prop('ch_campfire_hanging_pot', *FIRE, 0, 20)
mark('outpost_fire', *FIRE, 30)
m.entity('light', (*FIRE, 40), radius=320, intensity=1.5, _color='1 0.5 0.2', targetname='fire_light', **{'def': 'light_point_linear'})
prop('bc_militarytent_open', 170, -720, 0, 90)
for x in (-60, 60, 180, 300):
    prop('com_bedroll', x, -800, 0, 5 * (x % 7))
box(400, -640, 60, 60, 60)
for x, y in ((-330, -420), (700, -480), (760, 120), (320, 160), (-520, 700), (1200, 480)):                 # stacked crates: a man can stand behind them
    box(x, y, 60, 60, 74, top=SNOW)

for x, y in ((-2230, 130), (-1640, -190), (-820, 30), (30, 610), (690, -40), (1330, 74)):
    outpost_lamp(x, y)

# -- down into the pit ----------------------------------------------------------------------
door('shaft_top', 0, 1484, 0, 0, wide=112, high=112, look=MINE)
stairs('shaft', 0, 2060, 1500, (-56, 56), LEDGE, 0, 136, MINE)
door('shaft_foot', 0, 2060, 0, LEDGE, wide=112, high=112, look=MINE)
m.room('pit', (2076, -640, DEEP), (3300, 640, 420), floor='ch_ground_gravel01', wall=ROCK, ceil=SKY)
m.solid((2076, -640, DEEP), (2250, 640, LEDGE), ROCK, top=PLANK)
for k in range(27):                                                    # the steps, along the north wall
    m.solid((2250 + 20 * k, 540, DEEP), (2270 + 20 * k, 640, LEDGE - 8 * (k + 1) + 8), ROCK, top=PLANK)
for y0, y1 in ((-430, -170), (-110, 170), (230, 500)):                 # a rail of boards to look over
    m.solid((2238, y0, LEDGE), (2250, y1, LEDGE + 42), PLANK)
for x, h in ((2292, 144), (2376, 72)):                                 # or down over the crates, in the south
    box(x, -520, 80, 80, h, DEEP)
for lo, hi in (((3160, 460, DEEP), (3300, 640, -160)), ((3200, -640, DEEP), (3300, -470, -220)), ((2620, -640, DEEP), (2780, -600, -290))):
    m.solid(lo, hi, ROCK)
THEIRS = (2850, -60)
m.solid((THEIRS[0] - 130, THEIRS[1] - 130, DEEP), (THEIRS[0] + 130, THEIRS[1] + 130, DEEP + 16), 'ch_ground_gravel01')
prop('zombie_teleporter_pad', *THEIRS, DEEP + 16, name='bell')
for part in ('shaft', 'ring1', 'ring2', 'ring3', 'top'):
    prop('zombie_teleporter_mainframe_' + part, *THEIRS, DEEP + 16, name=f'bell_{part}')
m.solid((THEIRS[0] - 44, THEIRS[1] - 44, DEEP + 16), (THEIRS[0] + 44, THEIRS[1] + 44, DEEP + 200), 'clip')
use('trig_ring', (2776, -96, DEEP + 40), (2804, -24, DEEP + 90), 'GER_TUNGUSKA_HINT_RING')
m.entity('light', (*THEIRS, DEEP + 130), radius=420, intensity=.9, _color='0.35 0.65 1', targetname='bell_light', **{'def': 'light_point_linear'})
PIT = [(2420, 70, 28, 150), (2440, -260, 28, 130), (2590, 260, 28, 140), (2610, -90, 28, 130), (2700, -400, 130, 28), (2760, 330, 130, 28), (3060, 180, 28, 140), (3070, -300, 28, 130)]
for x, y, w, d in PIT:
    box(x, y, w, d, 44, DEEP)
for x, y in ((2560, -480), (2930, 440), (3150, -60)):
    box(x, y, 60, 60, 76, DEEP)
for x, y, z in ((2150, -290, LEDGE), (2520, 380, DEEP), (2480, -330, DEEP), (3130, 330, DEEP), (3080, -480, DEEP)):
    outpost_lamp(x, y, z)
hidden_room(1, -656, 2920, (2820, -850, DEEP), (3020, -656, DEEP + 128), 90, ROCK, MINE)
box(2900, -820, 70, 34, 30, DEEP)
prop('com_tableclock1', 2880, -820, DEEP + 30, 90)
prop('zombie_books_old5', 2990, -740, DEEP)
papers(2, 3230, 420, DEEP, 60)

lamp(1590, 0, 122, 240, '1 0.7 0.4', .8, CAGE)
lamp(1960, 0, 20, 240, '1 0.7 0.4', .8)
lamp(2920, -760, DEEP + 126, 220, '1 0.75 0.45', model=CAGE)

# -- the player and the guards ----------------------------------------------------------------
START = (-3230, -120, 8)
m.entity('info_player_start', START, angles='0 0 0')
round_of('round_a', 0, (-2360, 470, 'pause'), (-2360, -230, 'smoke'))
round_of('round_b', 0, (-1760, -560, 'stretch'), (-1760, 230, 'pause'))
round_of('round_c', 0, (-1080, -520, 'pause'), (-1080, 480, 'turn180'))
round_of('round_d', 0, (-600, 180, 'smoke'), (-600, 600, 'pause'))
round_of('round_e', 0, (240, -180, 'pause'), (240, 470, 'smoke'))
round_of('round_f', 0, (700, -420, 'pause'), (700, 440, 'turn180'))
# These four walk along the edges, which would else be a dark and empty way round everything.
round_of('edge_a', 0, (-2650, -910, 'pause'), (-1250, -910, 'smoke'))
round_of('edge_b', 0, (-1350, 940, 'pause'), (-2650, 940, 'stretch'))
round_of('edge_c', 0, (-640, 940, 'smoke'), (640, 940, 'pause'))
round_of('edge_d', 0, (1290, -900, 'pause'), (520, -900, 'smoke'))
for x, y, turn, way in ((-2360, 440, 270, 'round_a_1'), (-1760, -520, 90, 'round_b_1'), (-1080, -480, 90, 'round_c_1'), (-1420, 420, 20, None),
                        (-1500, -910, 180, 'edge_a_1'), (-1900, 940, 180, 'edge_b_1')):
    man('enemy_rus_assault', x, y, 0, turn, 'forest_guard', **({'script_noteworthy': way} if way else {}))
for x, y, turn, way in ((-840, 50, 180, None), (-420, -140, 270, None), (-500, -260, 27, None), (-600, 210, 90, 'round_d_1'), (240, -150, 90, 'round_e_1'),
                        (30, 690, 180, None), (700, -390, 90, 'round_f_1'), (1330, 40, 180, None),
                        (-100, 940, 180, 'edge_c_1'), (900, -900, 0, 'edge_d_1')):
    man('enemy_rus_assault', x, y, 0, turn, 'outpost_guard', **({'script_noteworthy': way} if way else {}))
round_of('round_g', LEDGE, (2165, -540, 'pause'), (2165, 480, 'smoke'))
round_of('round_h', DEEP, (2510, 440, 'pause'), (2510, -420, 'turn180'))
round_of('round_i', DEEP, (3190, -400, 'smoke'), (3190, 300, 'pause'))
for x, y, z, turn, way in ((2165, -500, LEDGE, 90, 'round_g_1'), (2510, 400, DEEP, 270, 'round_h_1'), (3190, -360, DEEP, 90, 'round_i_1'),
                           (2690, 120, DEEP, 310, None), (2880, 500, DEEP, 270, None)):
    man('enemy_rus_assault', x, y, z, turn, 'pit_guard', **({'script_noteworthy': way} if way else {}))
man('enemy_rus_commissar', 3010, -60, DEEP, 180, 'commander')

# -- where things happen -------------------------------------------------------------------------
m.trigger('trig_outpost', (-880, -1030, 0), (-760, 1030, 112))
m.trigger('trig_shaft', (1510, -56, -20), (1580, 56, 112))
m.trigger('trig_ledge', (2080, -200, LEDGE), (2140, 200, LEDGE + 112))
for name, x, y, z in (('obj_outpost', -900, 600, 48), ('obj_log', 190, 758, 50), ('obj_pit', 1450, 0, 48), ('obj_ring', 2790, -60, DEEP + 64),
                      ('start_outpost', -820, 760, 0), ('start_shaft', 1360, -30, 0), ('start_pit', 2110, 0, LEDGE)):
    mark(name, x, y, z)
for x, y, z in ((-2600, 0, 130), (-1500, 0, 130), (-300, 100, 130), (900, 0, 130), (222, 680, 70), (1780, 0, -20), (2160, 200, -120), (2700, 0, -300), (2920, -750, -380)):
    m.entity('reflection_probe', (x, y, z))

# -- paths for the soldiers ----------------------------------------------------------------------------
walk((-3330, -1030), (-910, 1030), 0, 170)
walk((-890, -1030), (1400, 1030), 0, 150)
walk((112, 572), (340, 788), 0)
r = next(r for r in m.rooms if r.name == 'shaft')
walk((2076, -640), (2236, 640), LEDGE)
walk((2262, -640), (3300, 530), DEEP, 130)
for k in range(1, 27, 5):
    node(2260 + 20 * k, 590, LEDGE - 8 * k)
node(2850, 590, DEEP)
door_points()
cover_points(LOGS, 0)
cover_points(PIT, DEEP)

if __name__ == '__main__':
    finish('ger_tunguska', (START[0], START[1], 40))
