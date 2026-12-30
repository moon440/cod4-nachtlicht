# SPDX-License-Identifier: GPL-3.0-or-later
"""ger_nordlicht.py - mission 3, "Works Nordlicht, August 1944".

    python tools/maps/ger_nordlicht.py        writes src/map_source/ger_nordlicht.map

The works are invented, like everybody in them: two long tunnels with rails, joined by cross
halls, in which rockets are put together, and a chamber from which one is launched.

Hall A is a ride: a wagon with a motor and an MG42, three barricades of fuel barrels, and a
brake that fails at the east tunnel. The launch chamber is a race round five valves.

Plan (north up, not to scale):
                                  [breach]                  [ VALLEY, night ]
  [============ hall A, rails ============]<[east tunnel]          ^
   ^START  >office                | stores            [way out]>>>>>|
                                  v                       ^
  gate<[============ hall B, rockets ==============]>[ LAUNCH CHAMBER, open to the sky ]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pieces import *                                                  # noqa: E402,F403

SKY, ROCK, PLANK = 'sky_cargo', 'jeepride_rockwall_01', 'ch_woodplank01'
FLOOR, STEEL, RUST, CONCRETE = 'ch_concrete_floor01', 'ch_metal_diamondplating', 'ch_metal_rusty_01', 'ch_concretewall09'
HALL = dict(floor=FLOOR, wall=CONCRETE, ceil='icbm_tunnelwall')
MINE = dict(floor='ch_ground_gravel01', wall=ROCK, ceil=ROCK)
m.world = {
    'ambient': '0.08', '_color': '0.7 0.8 1', 'diffusefraction': '0.5', 'contrastGain': '.2',
    'sundirection': '-52 60 0', 'sunlight': '.55', 'suncolor': '0.62 0.74 1',
    'sundiffusecolor': '0.4 0.5 0.7', 'sunRadiosity': '1',
}
CAGE = 'lights_cagelight_wht_on'


def box(x, y, w, d, h, look, z=0):
    m.solid((x - w / 2, y - d / 2, z), (x + w / 2, y + d / 2, z + h), look)


def rails(x0, x1, y):
    for side in (-28, 28):
        m.solid((x0, y + side - 2, 0), (x1, y + side + 2, 4), RUST)


def crates(places, z=0):
    for x, y in places:                                               # stacked: a man can stand behind them
        box(x, y, 60, 60, 72, PLANK, z)


# -- where they arrive: a cross hall used as a store --------------------------------
m.room('arrival', (60, -820, 0), (460, -16, 176), **HALL)
crates([(110, -340), (110, -260), (410, -200), (400, -760)])
box(110, -600, 60, 130, 44, PLANK)
box(400, -330, 60, 90, 44, PLANK)
poster('feind', 60, -160, 72, 0, wide=30, high=42)
door('office_door', 0, 460, -560, 0, wide=64)
m.room('office', (476, -700, 0), (800, -420, 120), **BARE)
prop('com_folding_table', 740, -560, 0, 0, solid=(19, 41, 34))
m.entity('script_model', (742, -566, 41), model='weapon_usa_tesla', angles='0 100 90', targetname='blitz')
use('trig_blitz', (712, -600, 36), (764, -520, 66), 'GER_NORDLICHT_HINT_BLITZ')
prop('com_folding_table', 560, -446, 0, 90, solid=(41, 19, 34))
papers(1, 540, -446, 34, 80)
radio('radio_office', 588, -444, 34, 270)
for y in (-660, -634):
    prop('com_locker_double', 500, y, 0, 90, solid=(4, 4, 4))
box(488, -647, 20, 60, 78, 'clip')
poster('kohlenklau', 640, -700, 70, 90)

# -- hall A -------------------------------------------------------------------------
door('hall_door', 1, -16, 260, 0, wide=128, high=128, look=HALL)
m.room('hall_a', (0, 0, 0), (2600, 400, 260), **HALL)
rails(0, 2600, 200)
rails(900, 2600, 330)
for x in range(100, 2600, 400):                                       # the ribs of the vault
    box(x, 8, 32, 16, 260, CONCRETE)
    box(x, 392, 32, 16, 260, CONCRETE)
poster('raeder', 700, 400, 120, 270, wide=192, high=24)
for x, y in ((1330, 330), (1890, 330)):
    prop('com_prop_rail_woodboxcar_closed' if x < 1500 else 'com_prop_rail_woodboxcar_open', x, y, 0, 0, solid=(188, 53, 161))
# The wagon: x 330 to 500 at the start, and a lane of y 145 to 255 kept free before it.
WAGON = [((330, 152, 18), (500, 248, 28), PLANK), ((330, 152, 28), (500, 157, 46), RUST), ((330, 243, 28), (500, 248, 46), RUST),
         ((490, 157, 28), (500, 243, 58), STEEL), ((330, 157, 28), (352, 243, 64), STEEL)]
WAGON += [((x - 14, y - 5, 4), (x + 14, y + 5, 18), RUST) for x in (366, 464) for y in (172, 228)]
m.entity('script_brushmodel', spawnflags='1', targetname='wagon', brushes=WAGON)
# With a name, CoD4 does not look for a soldier's place behind it.
m.entity('misc_turret', (478, 200, 66), angles='0 0 0', targetname='mg42', weaponinfo='ger_mg42', model='weapon_ger_mg_mg42',
         leftarc='70', rightarc='70', toparc='20', bottomarc='25')
use('trig_wagon', (352, 100, 20), (478, 150, 70), 'GER_NORDLICHT_HINT_WAGON')
BARRICADES = (1000, 1520, 2060)
for k, x in enumerate(BARRICADES, 1):
    m.entity('script_brushmodel', spawnflags='1', targetname=f'barricade_{k}', brushes=[
        ((x - 30, 150, 0), (x + 30, 198, 46), PLANK), ((x - 26, 202, 0), (x + 32, 250, 40), PLANK)])       # low: he shall see who stands behind it
    for y in (166, 200, 234):
        prop('com_barrel_benzin', x - 46, y, 0, 40 + y, name=f'fuel_{k}')
m.entity('script_brushmodel', spawnflags='1', targetname='rubble', brushes=[
    ((2580, 110, 0), (2640, 290, 70), ROCK), ((2600, 116, 70), (2660, 284, 144), ROCK), ((2540, 150, 0), (2580, 230, 34), ROCK)])
# South of the rails a way of y 90 to 150 stays free, or nobody gets past the barricades.
HALL_A = [(420, 340, 28, 84), (700, 52, 28, 70), (760, 340, 28, 90), (1070, 52, 28, 70),
          (1290, 52, 28, 70), (1590, 52, 28, 70), (1800, 52, 28, 70), (2180, 52, 28, 70)]
for x, y, w, d in HALL_A:
    box(x, y, w, d, 44, PLANK)
crates([(2480, 50), (2500, 350)])
for x, y in ((1190, 40), (1440, 60), (1690, 60), (1920, 60), (2150, 372)):
    prop('com_barrel_benzin', x, y, 0, 40, name='explodable_barrel', solid=(10, 10, 40))
hidden_room(1, 400, 1000, (890, 416, 0), (1110, 580, 128), 270, CONCRETE, MINE)
box(940, 556, 80, 34, 30, PLANK)
prop('com_tableclock1', 925, 556, 30, 270)
prop('zombie_books_open', 960, 554, 30, 80)
m.entity('weapon_ger_blitz', (1060, 520, 12), angles='0 40 0')
door('east_a_mouth', 0, 2600, 200, 0, wide=160, high=144, look=MINE)
m.room('east_a', (2616, 120, 0), (3300, 280, 176), **MINE)
door('breach_a_mouth', 1, 400, 2280, 0, wide=128, high=128, look=MINE)
m.room('breach_a', (2200, 416, 0), (2360, 1000, 152), **MINE)

# -- the storeroom: shelves up to the roof ----------------------------------------------
door('stores_in', 1, -16, 2300, 0, wide=112, high=112, look=MINE)
m.room('stores', (2160, -1084, 0), (2440, -16, 176), **MINE)
for x0, x1 in ((2160, 2212), (2388, 2440)):
    for k in range(6):
        y = -1040 + k * 160
        for z in (14, 50, 86, 122):                                   # four boards
            m.solid((x0, y, z), (x1, y + 120, z + 4), PLANK)
        for py in (y, y + 116):
            m.solid((x1 - 4 if x0 == 2160 else x0, py, 0), (x1 if x0 == 2160 else x0 + 4, py + 4, 140), PLANK)
        for z in (18, 54, 90):                                        # crates; the papers lie on the fourth shelf from the south
            for j in range(4):
                if k != 3 and (k * 5 + j * 3 + z // 18 + (x0 > 2160)) % 4 < 2:
                    prop('ch_crate24x24', x0 + 12, y + 6 + 28 * j, z)
papers(2, 2192, -500, 54, 15)
door('stores_out', 1, -1100, 2300, 0, wide=112, high=112, look=MINE)

# -- hall B: the rockets -------------------------------------------------------------
m.room('hall_b', (900, -1500, 0), (3400, -1100, 260), **HALL)
rails(900, 3400, -1300)
for x in range(1200, 3400, 400):
    box(x, -1108, 32, 16, 260, CONCRETE)
    box(x, -1492, 32, 16, 260, CONCRETE)
# Lying rockets: turned an eighth, so that the fins clear the floor.
for x in (1820, 2560):
    m.entity('script_model', (x, -1300, 66), model='ger_v2', angles='45 90 90', targetname='prop')
    box(x + 270, -1300, 440, 64, 14, STEEL, 6)
    for dx in (90, 430):
        box(x + dx, -1300, 20, 60, 14, RUST, 20)
    m.solid((x, -1334, 20), (x + 500, -1266, 98), 'clip')
HALL_B = [(1240, -1210, 28, 100), (1240, -1400, 28, 100), (1700, -1160, 28, 90), (1700, -1440, 28, 90), (1960, -1220, 28, 80), (2100, -1420, 28, 90),
          (2140, -1170, 28, 90), (2440, -1340, 28, 110), (2660, -1420, 28, 90), (2760, -1200, 28, 90), (3000, -1430, 28, 90), (3180, -1240, 28, 120)]
for x, y, w, d in HALL_B:
    box(x, y, w, d, 44, PLANK)
crates([(3260, -1450), (3230, -1130), (980, -1460)])
for x, y in ((1790, -1390), (2470, -1210), (2930, -1190), (2520, -1460)):
    prop('com_barrel_benzin', x, y, 0, 40, name='explodable_barrel', solid=(10, 10, 40))
poster('raeder', 1330, -1500, 120, 90, wide=192, high=24)
poster('feind', 1330, -1100, 72, 270, wide=30, high=42)
door('side_b_mouth', 1, -1516, 2700, 0, wide=128, high=128, look=MINE)
m.room('side_b', (2620, -2100, 0), (2780, -1516, 152), **MINE)

# The gate the night shift is locked behind, and its lever.
door('shift_door', 0, 884, -1300, 0, wide=120, high=112, look=MINE)
m.room('shift_tunnel', (300, -1380, 0), (884, -1220, 152), **MINE)
m.entity('script_brushmodel', spawnflags='1', targetname='shift_gate', brushes=[((888, -1360, 0), (896, -1240, 112), STEEL)])
box(916, -1200, 20, 30, 40, STEEL)
prop('zombie_teleporter_control_panel', 916, -1200, 41, 90)
use('trig_shift', (906, -1224, 42), (946, -1176, 74), 'GER_NORDLICHT_HINT_SHIFT')

# -- the launch chamber ----------------------------------------------------------------
door('launch_door', 0, 3400, -1300, 0, wide=128, high=128, look=HALL)
m.room('launch', (3416, -1900, 0), (4616, -700, 1000), floor=FLOOR, wall=ROCK, ceil=SKY)
ROCKET = (4040, -1300)
box(*ROCKET, 170, 170, 24, STEEL)
m.entity('script_model', (*ROCKET, 30), model='ger_v2', angles='0 45 0', targetname='rocket')
box(*ROCKET, 74, 74, 560, 'clip', 24)
for y in (-1400, -1330):                                              # the tower beside it
    for x in (4140, 4210):
        box(x, y, 10, 10, 520, RUST)
for z in (120, 240, 360, 480):
    m.solid((4135, -1405, z), (4215, -1325, z + 6), STEEL)
for lo, hi in (((3416, -900, 0), (3560, -700, 260)), ((3416, -1900, 0), (3580, -1760, 200)), ((4440, -900, 0), (4616, -700, 320)), ((4460, -1420, 0), (4616, -1290, 180))):
    m.solid(lo, hi, ROCK)
# The console stands behind a wall that shields it from the flame.
m.solid((3700, -1400, 0), (3716, -1200, 52), CONCRETE)
m.solid((3640, -1350, 0), (3666, -1250, 40), STEEL)
prop('zombie_teleporter_control_panel', 3652, -1300, 41, 270)
use('trig_console', (3634, -1326, 42), (3672, -1274, 76), 'GER_NORDLICHT_HINT_CONSOLE')
prop('com_folding_table', 3500, -1130, 0, 90, solid=(41, 19, 34))
papers(3, 3500, -1130, 34, 100)
# Five valves, far apart on purpose: each stands on a post, its wheel turned to the room.
VALVES = [(4430, -800, 180), (3500, -1750, 90), (4450, -1355, 180), (3490, -910, 270), (4226, -1365, 0)]
for k, (x, y, turn) in enumerate(VALVES, 1):
    dx, dy = {0: (1, 0), 90: (0, 1), 180: (-1, 0), 270: (0, -1)}[turn]
    box(x, y, 20, 20, 64, RUST)
    box(x, y, 8, 8, 100, STEEL, 64)
    prop('ger_valve', x + 10 * dx, y + 10 * dy, 50, turn, name=f'valve_{k}')
    use(f'trig_valve_{k}', (x + 26 * dx - 14, y + 26 * dy - 14, 36), (x + 26 * dx + 14, y + 26 * dy + 14, 64), 'GER_NORDLICHT_HINT_VALVE')
    mark(f'obj_valve_{k}', x + 44 * dx, y + 44 * dy, 48)
SOUTH = [(3560, -1480, 150, 28), (3840, -1480, 150, 28), (3700, -1590, 130, 28), (3980, -1600, 130, 28), (3560, -1690, 120, 28), (3880, -1730, 130, 28)]
EAST = [(3860, -1160, 28, 130), (3880, -960, 28, 120), (4290, -1230, 28, 120), (4300, -1520, 28, 130), (4130, -1000, 28, 120), (4400, -1640, 28, 120)]
for x, y, w, d in SOUTH + EAST:
    box(x, y, w, d, 44, PLANK)
door('launch_s_mouth', 1, -1916, 3740, 0, wide=144, high=128, look=MINE)
m.room('launch_s', (3660, -2560, 0), (3820, -1916, 152), **MINE)
door('launch_e_mouth', 0, 4616, -1640, 0, wide=128, high=128, look=MINE)
m.room('launch_e', (4632, -1720, 0), (5280, -1560, 152), **MINE)

# -- the way out: two bends, then the valley ---------------------------------------------
door('escape_door', 1, -700, 4300, 0, wide=128, high=128, look=MINE)
m.entity('script_brushmodel', spawnflags='1', targetname='escape_gate', brushes=[((4236, -696, 0), (4364, -688, 128), STEEL)])
m.room('escape_1', (4230, -684, 0), (4370, -120, 152), **MINE)
door('escape_bend_1', 0, 4370, -190, 0, wide=112, high=112, look=MINE)
m.room('escape_2', (4386, -260, 0), (5200, -120, 152), **MINE)
door('escape_bend_2', 1, -120, 5130, 0, wide=112, high=112, look=MINE)
m.room('escape_3', (5060, -104, 0), (5200, 500, 152), **MINE)
door('escape_mouth', 1, 500, 5130, 0, wide=112, high=112, look=MINE)
ESCAPE = [(4270, -420, 60, 28), (4640, -225, 28, 60), (4860, -160, 28, 60), (5095, 120, 60, 28), (5165, 330, 60, 28)]
for x, y, w, d in ESCAPE:
    box(x, y, w, d, 44, PLANK)
GRASS = 'ch_ground_gravel02'
RIDGE = (90, 150, 130, 210, 260, 240, 330, 390, 440, 410, 470, 430, 350, 370, 280, 220, 240, 160, 110, 70)
m.room('valley', (3700, 516, 0), (6300, 2600, 3600), floor=GRASS, wall=SKY, ceil=SKY)
for lo, hi in (((3700, 516, 0), (5066, 820, 760)), ((5194, 516, 0), (6300, 820, 620)), ((5066, 516, 120), (5194, 820, 700)),
               ((3700, 820, 0), (4500, 960, 380)), ((5700, 820, 0), (6300, 1000, 300)), ((3700, 960, 0), (3780, 2600, 420)),
               ((6220, 1000, 0), (6300, 2600, 360)), ((3780, 2520, 0), (6220, 2600, 260)), ((4640, 820, 0), (4960, 900, 200))):
    m.solid(lo, hi, ROCK)
for k, h in enumerate(RIDGE):                                         # the hill the rocket climbs out of
    m.solid((4340 + k * 80, 2520 - h * .45, 0), (4420 + k * 80, 2520, h), ROCK)
for k, (x, y, kind) in enumerate(((4100, 1300, 'red_pine_xl'), (4480, 2050, 'red_pine_lg'), (4560, 2350, 'red_pine_xl'), (5720, 2300, 'red_pine_lg'),
                                  (5950, 1500, 'red_pine_xl'), (5850, 2050, 'red_pine_xl'), (4250, 1750, 'red_pine_lg'), (5520, 1080, 'dead_pine_med'))):
    prop('foliage_' + kind, x, y, 0, 47 * k, name='tree', solid=(12, 12, 220))
for x, y, w, d in ((5000, 1240, 160, 30), (5320, 1340, 150, 30)):
    box(x, y, w, d, 40, ROCK)
# It rises ahead of the player as he comes out, not behind his back; until then it is inside the hill.
m.entity('script_model', (5140, 2425, -190), model='ger_v2', angles='0 45 0', targetname='rocket_far')

# -- lamps ---------------------------------------------------------------------------------
WHITE, WARM = '0.86 0.93 1', '1 0.8 0.55'
for y in (-700, -440, -160):
    lamp(260, y, 174, 330, WHITE, model=CAGE)
lamp(640, -560, 118, 300, WARM, model=CAGE)
lamp(1000, 500, 126, 220, WARM, .9, CAGE)
for x in range(160, 2600, 390):
    lamp(x, 200, 258, 480, WHITE, 1.6, CAGE)
for x in (2760, 3100):
    lamp(x, 200, 150, 260, WARM, .8)
for y in (560, 860):
    lamp(2280, y, 130, 240, WARM, .8)
for y in (-160, -540, -920):
    lamp(2300, y, 174, 300, WARM, .8, CAGE)
for x in range(1000, 3400, 390):
    lamp(x, -1300, 258, 480, WHITE, 1.6, CAGE)
for y in (-1660, -1950):
    lamp(2700, y, 130, 240, WARM, .8)
for x in (420, 720):
    lamp(x, -1300, 150, 220, WARM, .5)
for x, y in ((3600, -1000), (3600, -1650), (4300, -900), (4420, -1500), (3960, -1500), (3960, -1080)):
    lamp(x, y, 230, 620, WHITE, 1.9)
m.entity('light', (ROCKET[0] - 120, ROCKET[1], 420), radius=760, intensity=2, _color='0.75 0.85 1', **{'def': 'light_point_linear'})
for y in (-2100, -2400):
    lamp(3740, y, 130, 240, WARM, .8)
for x in (4760, 5080):
    lamp(x, -1640, 130, 240, WARM, .8)
for x, y in ((4300, -560), (4300, -260), (4560, -190), (4900, -190), (5130, 0), (5130, 320)):
    lamp(x, y, 150, 260, '1 0.3 0.2', 1, 'lights_cagelight_red_on')

# -- the player, his squad, the enemy --------------------------------------------------------
START = (260, -760, 8)
m.entity('info_player_start', START, angles='0 90 0')
man('ally_ger_officer', 260, -590, 0, 90, 'officer', script_friendname='Hptm. Reuter')
man('ally_ger_rifle', 200, -680, 0, 80, 'squad', script_friendname='Ogfr. Lindner')
man('ally_ger_rifle', 330, -650, 0, 100, 'squad', script_friendname='Gefr. Matthes')
man('ally_ger_rifle', 190, -500, 0, 90, 'squad', script_friendname='Gren. Vogt')
man('ally_ger_technician', 3580, -1240, 0, 180, 'doctor', script_friendname='Dr. Halvard')
for name, spots in (
        ('hall_wave_1', [(2700, 160), (2700, 240), (2800, 200), (2900, 160), (2900, 240), (3000, 200), (3100, 160)]),
        ('hall_wave_2', [(2250, 560), (2320, 560), (2250, 680), (2320, 680), (2280, 800), (2280, 900), (2800, 160)]),
        ('hall_wave_3', [(2700, 160), (2700, 240), (2800, 200), (2900, 160), (2320, 560), (2250, 680), (2320, 800)]),
        ('b_wave_1', [(2360, -1420), (2600, -1160), (2820, -1440), (2850, -1160), (3080, -1330), (3100, -1180), (3120, -1450)]),
        ('b_wave_2', [(2660, -1620), (2740, -1620), (2660, -1740), (2740, -1740), (2700, -1860), (2700, -1980)]),
        ('launch_wave_1', [(3700, -2060), (3780, -2060), (3700, -2180), (3780, -2180), (3700, -2320), (3780, -2320)]),
        ('launch_wave_2', [(4740, -1680), (4740, -1600), (4860, -1680), (4860, -1600), (4980, -1680), (4980, -1600)]),
        ('launch_wave_3', [(3700, -2120), (3780, -2120), (3700, -2260), (3780, -2260), (4800, -1680), (4800, -1600), (4940, -1640)]),
        ('escape_wave', [(4760, -190), (4960, -220), (5130, -190), (5130, 220), (5130, 420)])):
    for k, (x, y) in enumerate(spots):
        man('enemy_rus_marksman' if k == 5 else 'enemy_rus_assault', x, y, 0, 270 if name.startswith('escape') and x > 5100 else 180, name)
man('enemy_rus_commissar', 2320, 910, 0, 270, 'hall_wave_2')
man('enemy_rus_commissar', 2740, -1930, 0, 90, 'b_wave_2')

# -- where things happen -----------------------------------------------------------------------
m.trigger('trig_hall', (0, 0, 0), (460, 400, 128))
m.trigger('trig_stores', (2160, -420, 0), (2440, -200, 128))
m.trigger('trig_hall_b', (2160, -1420, 0), (2440, -1084, 128))
m.trigger('trig_side_b', (1950, -1500, 0), (2100, -1100, 128))
m.trigger('trig_launch', (3420, -1420, 0), (3560, -1180, 128))
m.trigger('trig_out', (4700, 980, 0), (5650, 2500, 128))
for name, x, y, z in (('obj_blitz', 730, -560, 50), ('obj_hall', 420, 200, 48), ('obj_wagon', 420, 110, 48), ('seat', 440, 200, 28), ('thrown', 2230, 118, 8), ('crash', 2570, 200, 40), ('obj_stores', 2300, -120, 48), ('obj_shift', 926, -1200, 58),
                      ('obj_b', 2700, -1300, 120), ('obj_launch', 3480, -1300, 48), ('obj_console', 3653, -1300, 58), ('obj_hold', 3700, -1440, 48), ('obj_out', 5130, 1100, 48),
                      ('squad_arrival', 260, -240, 0), ('squad_hall', 240, 100, 0), ('ride_1', 760, 118, 0), ('ride_2', 1140, 118, 0), ('ride_3', 1660, 118, 0), ('squad_stores', 2300, -600, 0), ('squad_shift', 1300, -1300, 0),
                      ('squad_b', 2000, -1220, 0), ('squad_launch', 3600, -1440, 0), ('squad_out', 5130, 1150, 0),
                      ('soviet_hall_1', 1230, 190, 0), ('soviet_hall_2', 1770, 190, 0), ('soviet_hall_3', 2350, 180, 0), ('soviet_b', 2490, -1230, 0), ('soviet_launch', 3760, -1540, 0), ('soviet_escape', 4980, -190, 0)):
    mark(name, x, y, z)
for x, y, z in ((1200, 380, 4), (1180, -1130, 4), (3500, -1040, 4)):
    m.entity('weapon_mp44', (x, y, z + 8), angles='0 90 0')
for x, y, z in ((1660, -1200, 4), (3480, -1180, 4)):                 # the second prototype's shots, for the first
    m.entity('weapon_ger_blitz', (x, y, z + 8), angles='0 90 0')
for x, y, z in ((260, -420, 90), (640, -560, 70), (500, 200, 130), (1700, 160, 130), (2900, 200, 90), (2280, 700, 80), (2300, -560, 90), (1500, -1200, 130),
                (2650, -1180, 130), (600, -1300, 80), (2700, -1800, 80), (3900, -1450, 160), (4300, -400, 80), (4800, -190, 80), (5130, 200, 80), (5130, 1500, 160)):
    m.entity('reflection_probe', (x, y, z))

# -- paths for the soldiers ---------------------------------------------------------------------
walk((0, 0), (2600, 142), 0)
walk((0, 235), (860, 400), 0)                                         # none north of the barricades: soldiers pass them on the south side
walk((2170, 235), (2600, 400), 0)
for name in ('arrival', 'office', 'east_a', 'breach_a', 'stores', 'hall_b', 'side_b', 'launch', 'launch_s', 'launch_e', 'escape_1', 'escape_2', 'escape_3'):
    r = next(r for r in m.rooms if r.name == name)
    walk(r.lo[:2], r.hi[:2], r.lo[2])
walk((4560, 960), (5700, 2400), 0, 180)
node(5130, 860, 0)
node(5130, 640, 0)
door_points()
cover_points(HALL_A + HALL_B + SOUTH + EAST, 0)

if __name__ == '__main__':
    finish('ger_nordlicht', START)
