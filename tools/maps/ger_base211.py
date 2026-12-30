# SPDX-License-Identifier: GPL-3.0-or-later
"""ger_base211.py - mission 4, "Station 211, Antarctica, February 1952".

    python tools/maps/ger_base211.py        writes src/map_source/ger_base211.map

A German ship did photograph this coast from the air in 1939 and call it Neuschwabenland.
That a station stayed there is a legend, and so is the flying disc; both are used here as
legends. Everything else is the campaign's invention.

Plan (north up, not to scale):

                  |   the storm   | [mess hut]                 |     [quarters]
   ICE FIELD:     |   START  ->   |       (gun)  mast          >stair>[ ice hall ]>drift>[ HANGAR: disc, Bell ]
   3 machines     |               |   [radio hut]              |  z -192
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pieces import *                                                  # noqa: E402,F403

DEEP = -192
SKY, SNOW, TROD, PLANK, STEEL = 'sky_sp_icbm_a', 'ch_ground_snowclean_1', 'ch_ground_snowclean_2', 'ch_woodplank01', 'ch_metal_diamondplating'
OUTSIDE = dict(floor=TROD, wall=SKY, ceil=SKY)
ICE = dict(floor=TROD, wall=SNOW, ceil=SNOW)                           # snow under blue lamps passes for ice
m.world = {
    'ambient': '0.16', '_color': '0.85 0.92 1', 'diffusefraction': '0.7', 'contrastGain': '.15',
    'sundirection': '-28 210 0', 'sunlight': '.7', 'suncolor': '0.9 0.95 1',
    'sundiffusecolor': '0.7 0.78 0.9', 'sunRadiosity': '1',
}
CAGE = 'lights_cagelight_wht_on'


def box(x, y, w, d, h, look, z=0, **sides):
    m.solid((x - w / 2, y - d / 2, z), (x + w / 2, y + d / 2, z + h), look, **sides)


def hut(x0, y0, x1, y1, south):
    """Four plank walls and a snowed-in roof; the door is in the middle of one long side."""
    mid = (x0 + x1) / 2
    for x in (x0, x1 - 12):
        m.solid((x, y0, 0), (x + 12, y1, 108), PLANK)
    for y, open_ in ((y0, south), (y1 - 12, not south)):
        if open_:
            m.solid((x0 + 12, y, 0), (mid - 32, y + 12, 108), PLANK)
            m.solid((mid + 32, y, 0), (x1 - 12, y + 12, 108), PLANK)
            m.solid((mid - 32, y, 94), (mid + 32, y + 12, 108), PLANK)
            DOORS.append((1, y + 6, mid, 0))
        else:
            m.solid((x0 + 12, y, 0), (x1 - 12, y + 12, 108), PLANK)
    m.solid((x0 - 14, y0 - 14, 108), (x1 + 14, y1 + 14, 124), PLANK, top=SNOW)


# -- the plateau --------------------------------------------------------------------
m.room('plateau', (-3200, -1400, 0), (700, 1400, 1400), **OUTSIDE)
for k, x in enumerate(range(-3000, 700, 420)):                         # drifts along the edge, so that no wall shows
    m.solid((x - 210, 1330, 0), (x + 210, 1400, 120 + 60 * (k % 3)), SNOW)
    m.solid((x - 210, -1400, 0), (x + 210, -1330, 100 + 50 * (k % 4)), SNOW)
for k, y in enumerate(range(-1200, 1400, 400)):
    m.solid((-3200, y - 200, 0), (-3140, y + 200, 130 + 40 * (k % 3)), SNOW)
for lo, hi in (((640, -1400, 0), (700, -72, 420)), ((640, 72, 0), (700, 1400, 480)), ((640, -72, 128), (700, 72, 440)), ((520, -1400, 0), (640, -560, 240)), ((540, 500, 0), (640, 1400, 280))):
    m.solid(lo, hi, SNOW)

hut(-1180, 280, -780, 620, True)                                       # mess
prop('com_longdiningtable', -1000, 480, 0, 0, solid=(56, 24, 35))
for k in range(5):                                                    # five plates for five men
    box(-1044 + k * 22, 468 + 24 * (k % 2), 9, 9, 2, 'icbm_greymetal', 35)
for x, y, turn in ((-1040, 520, 270), (-990, 520, 270), (-1040, 440, 90), (-980, 440, 90), (-930, 480, 180)):
    prop('com_restaurantchair_1', x, y, 0, turn)
prop('zombie_books_open', -960, 482, 35, 80)
use('trig_log', (-980, 462, 38), (-940, 502, 70), 'GER_BASE211_HINT_LOG')
radio('radio_mess', -1140, 580, 34, 300)
box(-1140, 580, 50, 40, 34, PLANK)
prop('com_barrel_benzin', -812, 588, 0, 0, solid=(14, 14, 44))

hut(-940, -700, -620, -420, False)                                     # radio hut
box(-780, -668, 200, 36, 34, PLANK)
prop('static_berlin_ger_radio', -840, -668, 34, 90)
papers(1, -760, -666, 34, 100)
prop('com_bunker_seat', -780, -624, 0, 90)

box(-560, 40, 12, 12, 420, 'ch_metal_rusty_01')                          # the mast
box(-560, 40, 60, 60, 18, SNOW)
m.entity('light', (-530, 40, 90), radius=380, intensity=1.2, _color='1 0.7 0.4', **{'def': 'light_point_linear'})
prop('mil_sandbag_desert_long', -1300, 0, 0, 0, solid=(11, 84, 33))
m.entity('misc_turret', (-1296, 0, 40), angles='0 180 0', targetname='mg42', weaponinfo='ger_mg42', model='weapon_ger_mg_mg42',
         leftarc='45', rightarc='45', toparc='15', bottomarc='20')
WEST = [(-1250, -220, 28, 150), (-1250, 210, 28, 130), (-1040, -300, 28, 130), (-1040, 60, 28, 130),                    # ours, against the west
        (-1720, -360, 28, 150), (-1760, 90, 28, 150), (-1800, 480, 28, 140), (-1980, -130, 28, 150), (-2040, 300, 28, 150),
        (-2180, -480, 28, 150), (-2300, 60, 28, 150), (-2480, 420, 28, 150), (-2560, -260, 28, 150)]
SOUTH = [(-420, -240, 150, 28), (-160, -200, 150, 28), (-460, 220, 140, 28), (120, -260, 140, 28),                      # ours, against the south
         (-400, -640, 150, 28), (-120, -580, 150, 28), (180, -620, 150, 28), (-300, -860, 150, 28), (20, -880, 150, 28), (320, -860, 130, 28)]
for x, y, w, d in WEST + SOUTH:
    box(x, y, w, d, 44, SNOW)
for x, y, look in ((-1880, 700, PLANK), (-1500, -700, PLANK), (-140, 420, PLANK), (240, 260, PLANK), (420, -300, PLANK)):
    box(x, y, 66, 66, 76, look, top=SNOW)
for x, y, turn in ((-2350, 900, 40), (-2700, -1000, 110), (-400, 980, 10)):
    prop('prop_misc_rock_boulder_snow_02', x, y, 0, turn, solid=(100, 70, 80))
for x, y in ((-1640, -160), (-1880, 240), (-2100, -300), (-230, -700), (100, -700), (-60, -420)):
    prop('com_barrel_benzin', x, y, 0, 40, name='explodable_barrel', solid=(10, 10, 40))

# -- into the ice -------------------------------------------------------------------
door('ice_door', 0, 700, 0, 0, wide=112, high=112, look=ICE)
m.room('ice_way', (716, -72, 0), (1200, 72, 136), **ICE)
WAY = [(860, -44, 40, 56), (1040, 44, 40, 56)]
door('stair_top', 0, 1200, 0, 0, wide=112, high=112, look=ICE)
stairs('stair', 0, 1600, 1216, (-56, 56), DEEP, 0, 136, ICE)
door('stair_foot', 0, 1600, 0, DEEP, wide=112, high=112, look=ICE)
m.room('ice_hall', (1616, -280, DEEP), (2400, 280, -8), **ICE)
for x in (1860, 2150):
    for y in (-120, 120):
        box(x, y, 60, 60, 184, SNOW, DEEP)
HALL = [(1750, 0, 28, 120), (2000, -190, 28, 130), (2000, 180, 28, 130), (2060, 0, 28, 120), (2270, -170, 28, 120), (2280, 170, 28, 120)]
door('quarters_door', 1, 280, 1980, DEEP, wide=64, look=ICE)
m.room('quarters', (1780, 296, DEEP), (2200, 540, -64), floor=PLANK, wall=PLANK, ceil=PLANK)
for k in range(5):                                                    # five beds, one never used
    box(1826 + k * 82, 500, 40, 76, 18, PLANK, DEEP)
box(1810, 330, 40, 40, 34, PLANK, DEEP)
papers(2, 1810, 330, DEEP + 34, 30)
hidden_room(0, 2200, 400, (2216, 316, DEEP), (2390, 490, -64), 180, PLANK, ICE)
box(2350, 440, 40, 76, 18, PLANK, DEEP)                                # a sixth bed, slept in
box(2250, 470, 50, 30, 30, PLANK, DEEP)
prop('com_tableclock1', 2250, 470, DEEP + 30, 270)
chalk(2390, 380, DEEP + 62, 180)
m.entity('weapon_ger_blitz', (2300, 350, DEEP + 12), angles='0 90 0')
door('drift_in', 0, 2400, 0, DEEP, wide=112, high=112, look=ICE)
m.room('drift', (2416, -72, DEEP), (2800, 72, -48), **ICE)
door('drift_out', 0, 2800, 0, DEEP, wide=112, high=112, look=ICE)

# -- the hangar ----------------------------------------------------------------------
m.room('hangar', (2816, -900, DEEP), (4600, 900, 280), **ICE)
for lo, hi in (((2816, 700, DEEP), (3000, 900, 100)), ((2816, -900, DEEP), (2960, -760, 60)), ((4440, 640, DEEP), (4600, 900, 120)), ((4420, -900, DEEP), (4600, -720, 80)),
               ((3600, 820, DEEP), (3760, 900, -40)), ((3500, -900, DEEP), (3700, -820, 0))):
    m.solid(lo, hi, SNOW)
DISC = (3480, 0)
m.entity('script_model', (*DISC, DEEP + 64), model='ger_disc', angles='0 9 0', targetname='disc')
for dx, dy in ((130, 0), (-70, 115), (-70, -115)):                      # its legs, and a chain each
    box(DISC[0] + dx, DISC[1] + dy, 14, 14, 74, 'ch_metal_rusty_01', DEEP)
    box(DISC[0] + dx, DISC[1] + dy, 40, 40, 6, STEEL, DEEP)
for w, d in ((330, 330), (430, 190), (190, 430)):
    box(*DISC, w, d, 190, 'clip', DEEP)
BELL = (4180, 0)
box(*BELL, 300, 300, 16, STEEL, DEEP)
prop('zombie_teleporter_pad', *BELL, DEEP + 16, name='bell')
for part in ('shaft', 'ring1', 'ring2', 'ring3', 'top'):
    prop('zombie_teleporter_mainframe_' + part, *BELL, DEEP + 16, name=f'bell_{part}')
box(*BELL, 88, 88, 184, 'clip', DEEP + 16)
for x, y in ((3900, 600), (4080, -580)):
    prop('zombie_zapper_tesla_coil', x, y, DEEP, 90, name='coil', solid=(20, 20, 110))
HATCH = (DISC[0] - 230, 0, DEEP + 60)                                     # in front of the clip round the disc
use('trig_board', (HATCH[0] - 16, -34, DEEP + 40), (HATCH[0] + 10, 34, DEEP + 86), 'GER_BASE211_HINT_BOARD')
mark('obj_board', *HATCH)
prop('com_longdiningtable', 2960, 330, DEEP, 90, solid=(24, 56, 35))    # Halvard's desk
prop('zombie_books_open', 2958, 330, DEEP + 35, 100)
use('trig_sign', (2934, 308, DEEP + 38), (2980, 352, DEEP + 70), 'GER_BASE211_HINT_SIGN')
papers(3, 2960, 372, DEEP + 35, 10)
for z, places in ((0, WAY), (DEEP, HALL)):
    for x, y, w, d in places:
        box(x, y, w, d, 44, PLANK, z)

# -- the ice field -----------------------------------------------------------------------
# West of the plateau, seen only from the air (steers() in the script keeps the disc over
# it). The door in the drift is there for the tools: every room has to be reachable.
door('field_gap', 0, -3216, 0, 0, wide=64, high=64, look=OUTSIDE)
DOORS.pop()
FIELD = (-8816, -2400, -3216, 2400)
m.room('field', (FIELD[0], FIELD[1], 0), (FIELD[2], FIELD[3], 1500), **OUTSIDE)
m.solid((FIELD[0], FIELD[1], 340), (FIELD[2], FIELD[3], 600), 'lightgrid_volume')     # light for the disc, high up
for k in range(14):                                                    # drifts round the edge
    x = FIELD[0] + 200 + 400 * k
    m.solid((x - 200, 2330, 0), (x + 200, 2400, 160 + 70 * (k % 3)), SNOW)
    m.solid((x - 200, -2400, 0), (x + 200, -2330, 130 + 60 * (k % 4)), SNOW)
for k in range(12):
    y = -2200 + 400 * k
    m.solid((FIELD[0], y - 200, 0), (FIELD[0] + 70, y + 200, 180 + 60 * (k % 3)), SNOW)
    m.solid((FIELD[2] - 70, y - 200, 0), (FIELD[2], y + 200, 150 + 50 * (k % 4)), SNOW)
GATES = APART = [(-5200, -1250), (-6500, 1450), (-8000, -500)]           # APART: tools/paths.py lets the men there keep to themselves
TRACKS = [((-4300, 700), (-5900, 700)), ((-4300, -350), (-7300, -350)), ((-7100, -1700), (-7100, 600)), ((-5500, 2000), (-8000, 2000)), ((-4600, -1900), (-6500, -1900))]


def off_the_tracks(x, y, r):
    return all(not (min(a[0], b[0]) - 170 - r < x < max(a[0], b[0]) + 170 + r and min(a[1], b[1]) - 170 - r < y < max(a[1], b[1]) + 170 + r) for a, b in TRACKS) \
        and all(math.hypot(x - gx, y - gy) > 330 + r for gx, gy in GATES)


dice = random.Random(211)
placed = 0
while placed < 26:                                                     # pressure ridges and boulders
    x, y, w, d = dice.randrange(-8600, -3500, 20), dice.randrange(-2200, 2200, 20), dice.randrange(60, 380, 20), dice.randrange(60, 220, 20)
    if off_the_tracks(x, y, max(w, d) / 2):
        box(x, y, w, d, dice.randrange(40, 150, 10), SNOW)
        placed += 1
for k, (x, y) in enumerate(GATES, 1):                                    # a machine: a Bell of planks and wire, four coils round it
    name = f'gate_{k}'
    m.entity('script_origin', (x, y, 90), targetname='gate', script_noteworthy=name + '_mark')
    mark(name + '_mark', x, y, 90)
    box(x, y, 320, 320, 16, PLANK)
    for part in ('zombie_teleporter_pad', 'zombie_teleporter_mainframe_shaft', 'zombie_teleporter_mainframe_ring2', 'zombie_teleporter_mainframe_top'):
        prop(part, x, y, 16, name=name + '_mark_part')
    for dx, dy in ((-130, -130), (130, -130), (-130, 130), (130, 130)):
        prop('zombie_zapper_tesla_coil', x + dx, y + dy, 16, 45, name=name + '_mark_part')
    m.solid((x - 70, y - 70, 16), (x + 70, y + 70, 180), 'clip_metal')
    m.entity('light', (x, y, 230), radius=640, intensity=1.6, _color='1 0.35 0.2', **{'def': 'light_point_linear'})
    for n, (dx, dy) in enumerate(((-240, -90), (-240, 120), (240, -120), (250, 60), (0, 260))):
        man('enemy_rus_marksman' if n == 4 else 'enemy_rus_assault', x + dx, y + dy, 0, 90 * n, 'gate_guard')
    for dx, dy in ((-300, 0), (300, 150)):
        box(x + dx, y + dy, 66, 66, 60, PLANK, top=SNOW)
for k, (a, b) in enumerate(TRACKS):
    m.entity('script_model', (*a, 0), model='vehicle_bm21_mobile_cover', targetname='field_truck', target=f'track_{k}', angles='0 0 0',
             script_noteworthy='notvehicle')                            # or _vehicle.gsc wants a driver's script for it
    mark(f'track_{k}', *b, 0)
mark('sky_start', -3700, 0, 430, 180)

# -- lamps ------------------------------------------------------------------------------
BLUE, WARM, RED = '0.55 0.78 1', '1 0.75 0.45', '1 0.45 0.3'
lamp(-980, 450, 106, 330, WARM, 1.2, CAGE)
lamp(-780, -560, 106, 280, WARM, 1.1, CAGE)
for x in (800, 960, 1130):
    lamp(x, 0, 134, 260, BLUE, 1.1, CAGE)
lamp(1330, 0, 110, 270, BLUE)
lamp(1520, 0, 0, 270, BLUE)
for x in (1720, 2000, 2290):
    for y in (-190, 190):
        lamp(x, y, -10, 330, BLUE, 1.1, CAGE)
lamp(1980, 410, -66, 300, WARM, 1, CAGE)
for x in (2520, 2700):
    lamp(x, 0, -50, 240, BLUE, 1, CAGE)
for x, y in ((3000, 0), (3150, 560), (3150, -560), (3560, 560), (3560, -560), (3960, 380), (3960, -380), (4400, 0)):
    lamp(x, y, 60, 520, BLUE, 1)
m.entity('light', (DISC[0], DISC[1], DEEP + 260), radius=420, intensity=1.4, _color='0.9 0.95 1', **{'def': 'light_point_linear'})
m.entity('light', (*BELL, DEEP + 130), radius=700, intensity=1.5, _color='0.35 0.65 1', targetname='bell_light', **{'def': 'light_point_linear'})
lamp(2300, 400, -66, 220, WARM, 1, CAGE)
lamp(2960, 330, DEEP + 120, 220, WARM, 1)

# -- the player, his squad, the enemy -----------------------------------------------------
START = (-2760, -520, 8)
m.entity('info_player_start', START, angles='0 22 0')
man('ally_ger_officer', -2640, -400, 0, 20, 'officer', script_friendname='Hptm. Reuter')
man('ally_ger_rifle', -2600, -600, 0, 40, 'squad', script_friendname='Ogfr. Lindner')
man('ally_ger_rifle', -2540, -460, 0, 30, 'squad', script_friendname='Gefr. Matthes')
man('ally_ger_rifle', -2740, -680, 0, 50, 'squad', script_friendname='Gren. Vogt')
man('ally_ger_technician', 3010, 270, DEEP, 200, 'doctor', script_friendname='Dr. Halvard')
for name, z, turn, spots in (
        ('storm_wave_1', 0, 0, [(-2960, -200), (-2960, 0), (-2960, 200), (-3040, -100), (-3040, 100), (-3040, 320), (-2900, 420)]),
        ('storm_wave_2', 0, 90, [(-420, -1240), (-240, -1240), (-60, -1240), (120, -1240), (300, -1240), (-330, -1160), (30, -1160)]),
        ('hall_wave', DEEP, 180, [(2060, -240), (2080, 230), (2160, 20), (2330, -100), (2340, 100), (2330, 240)]),
        ):
    for k, (x, y) in enumerate(spots):
        man('enemy_rus_marksman' if k == 5 else 'enemy_rus_assault', x, y, z, turn, name)
man('enemy_rus_commissar', 200, -1160, 0, 90, 'storm_wave_2')
man('enemy_rus_commissar', 2200, -240, DEEP, 180, 'hall_wave')

# -- where things happen ---------------------------------------------------------------------
m.trigger('trig_huts', (-1400, -1000, 0), (-560, 1000, 128))
m.trigger('trig_way', (730, -72, 0), (860, 72, 112))
m.trigger('trig_stair', (1100, -72, 0), (1200, 72, 112))
m.trigger('trig_hall', (1620, -200, DEEP), (1720, 200, DEEP + 112))
m.trigger('trig_hangar', (2830, -260, DEEP), (3100, 420, DEEP + 128))
for name, x, y, z in (('obj_mess', -980, 380, 48), ('obj_log', -960, 482, 54), ('obj_gun', -1240, 0, 48), ('obj_down', 1680, 60, DEEP + 48), ('obj_way', 780, 0, 0), ('obj_hall', 2280, 0, DEEP + 48),
                      ('obj_doctor', 2900, 160, DEEP + 48), ('obj_sign', 2957, 330, DEEP + 54),
                      ('squad_huts', -1100, -60, 0), ('squad_way', 460, 0, 0), ('squad_stair', 1060, 0, 0), ('squad_hall', 1800, 0, DEEP), ('squad_hangar', 3100, 260, DEEP),
                      ('soviet_west', -1960, 0, 0), ('soviet_south', -160, -760, 0), ('soviet_hall', 2170, 40, DEEP)):
    mark(name, x, y, z)
for x, y, z in ((-860, 320, 4), (2120, 330, DEEP + 4), (3010, 420, DEEP + 4), (3700, -200, DEEP + 4)):
    m.entity('weapon_mp44', (x, y, z + 8), angles='0 90 0')
for x, y, z in ((-1150, 330, 4), (1700, 200, DEEP + 4), (2900, 420, DEEP + 4)):
    m.entity('weapon_ger_blitz', (x, y, z + 8), angles='0 90 0')
for x, y, z in ((-2400, 0, 130), (-1100, 0, 130), (0, 0, 130), (-980, 400, 70), (-780, -540, 70), (900, 0, 90), (1720, 0, -90), (2240, 0, -90), (1980, 400, -120),
                (2620, 0, -110), (3060, 0, -60), (3500, -400, -60), (4100, 250, -60), (-5200, -900, 200), (-7600, 400, 200)):
    m.entity('reflection_probe', (x, y, z))

# -- paths for the soldiers --------------------------------------------------------------------
walk((-3120, -1320), (630, 1320), 0, 180)
walk((-1168, 292), (-792, 608), 0)
walk((-928, -688), (-632, -432), 0)
for name in ('ice_way', 'ice_hall', 'quarters', 'drift', 'hangar'):
    r = next(r for r in m.rooms if r.name == name)
    walk(r.lo[:2], r.hi[:2], r.lo[2])
for x, y in GATES:
    walk((x - 420, y - 420), (x + 420, y + 420), 0, 140)
door_points()
cover_points(WEST + SOUTH + WAY, 0)
cover_points(HALL, DEEP)

if __name__ == '__main__':
    finish('ger_base211', (START[0], START[1], 40))
