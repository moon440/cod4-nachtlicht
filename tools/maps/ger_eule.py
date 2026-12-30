# SPDX-License-Identifier: GPL-3.0-or-later
"""ger_eule.py - mission 2, "Owl Mountains, November 1938".

    python tools/maps/ger_eule.py        writes src/map_source/ger_eule.map

The Owl Mountains are real; the dig of 1938 and what it found are invented.

Plan (north up, not to scale):

                                                              [RAVINE: four bends, the truck]
                                               [store]           [breach]
  SNOW   [hut]  |palisade|  YARD  >adit>stair>[ gallery ]>drift>[ CAVERN: the Bell ]
  z 0                                          [office]          z -192
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pieces import *                                                  # noqa: E402,F403

DEEP = -192
SKY, SNOW, ROCK, PLANK = 'sky_sp_icbm_a', 'ch_ground_snowclean_1', 'jeepride_rockwall_01', 'ch_woodplank01'
OUTSIDE = dict(floor=SNOW, wall=SKY, ceil=SKY)
MINE = dict(floor='ch_ground_gravel01', wall=ROCK, ceil=ROCK)
m.world = {
    'ambient': '0.1', '_color': '0.78 0.86 1', 'diffusefraction': '0.5', 'contrastGain': '.2',
    'sundirection': '-34 150 0', 'sunlight': '.75', 'suncolor': '0.86 0.92 1',
    'sundiffusecolor': '0.6 0.68 0.8', 'sunRadiosity': '1',
}


def rock(lo, hi):
    m.solid(lo, hi, ROCK, top=SNOW)


# -- the mountainside ----------------------------------------------------------
m.room('mountain', (-2700, -900, 0), (400, 900, 1000), **OUTSIDE)
rock((340, -900, 0), (400, -72, 560))                                 # the face the adit goes into
rock((340, 72, 0), (400, 900, 640))
rock((340, -72, 128), (400, 72, 500))
rock((230, -900, 0), (340, -430, 280))
rock((250, 440, 0), (340, 900, 330))
for x, w, h in ((-2440, 520, 300), (-1960, 440, 380), (-1500, 480, 320), (-1040, 440, 400), (-560, 520, 340), (-35, 530, 420)):
    rock((x - w / 2, 850, 0), (x + w / 2, 900, h))
    rock((x - w / 2, -900, 0), (x + w / 2, -850, h - 40))
rock((-2700, -850, 0), (-2640, 850, 360))
for x, y, r, h in ((-2350, 560, 90, 130), (-2100, -620, 110, 150), (-2050, 180, 60, 70), (-1820, -220, 70, 84), (-2300, -40, 40, 40)):
    rock((x - r, y - r * .7, 0), (x + r, y + r * .7, h))                # boulders on the way down

for k, (x, y, kind) in enumerate((                                     # trees, thinner towards the dig
        (-2560, 300, 'red_pine_xl'), (-2480, 700, 'red_pine_lg'), (-2230, 330, 'red_pine_lg'), (-2180, -300, 'dead_pine_lg'), (-2420, -720, 'red_pine_xl'),
        (-2000, 620, 'red_pine_xl'), (-1960, -40, 'dead_pine_med'), (-1900, -560, 'red_pine_lg'), (-1620, -640, 'red_pine_xl'), (-1560, -160, 'dead_pine_med'),
        (-1420, 740, 'red_pine_lg'), (-1080, 720, 'red_pine_lg'), (-760, -740, 'red_pine_xl'), (-300, 760, 'dead_pine_lg'), (60, -760, 'red_pine_lg'))):
    prop('foliage_' + kind, x, y, 0, 47 * k, name='tree', solid=(12, 12, 220))

for y0, y1 in ((-850, -70), (70, 400), (520, 850)):                    # the palisade, with two gates
    m.solid((-1300, y0, 0), (-1288, y1, 104), PLANK)
DOORS.extend([(0, -1294, 0, 0), (0, -1294, 460, 0)])

# The guard hut: in from the snow, out towards the yard.
for x in (-1700, -1472):
    m.solid((x, 380, 0), (x + 12, 460, 108), PLANK)
    m.solid((x, 520, 0), (x + 12, 600, 108), PLANK)
    m.solid((x, 460, 92), (x + 12, 520, 108), PLANK)
    DOORS.append((0, x + 6, 490, 0))
for y in (380, 588):
    m.solid((-1688, y, 0), (-1472, y + 12, 108), PLANK)
m.solid((-1712, 368, 108), (-1448, 612, 122), PLANK, top=SNOW)
m.solid((-1640, 392, 0), (-1560, 424, 32), PLANK)
radio('radio_hut', -1622, 408, 32, 90)
poster('opfern', -1610, 588, 62, 270)                                 # winter relief and youth hostels, 1930s
poster('herberge', -1560, 588, 62, 270)
papers(1, -1580, 408, 32, 20)
chalk(-1580, 392, 66, 90)                                             # the lesson: where a K is, there is something

# The yard. Cover runs along y: they come, and are come at, along x.
YARD = [(-1120, -150, 28, 150), (-1120, 210, 28, 150), (-1000, 480, 28, 140), (-960, -440, 28, 140), (-800, 20, 28, 170),
        (-560, -230, 28, 150), (-560, 240, 28, 150), (-420, 0, 28, 140), (-480, 530, 28, 140), (-500, -550, 28, 140),
        (-180, -180, 28, 150), (-180, 190, 28, 150), (-40, 430, 28, 130), (-40, -440, 28, 130), (70, 0, 28, 110)]
for x, y, w, d in YARD:
    m.solid((x - w / 2, y - d / 2, 0), (x + w / 2, y + d / 2, 44), PLANK, top=SNOW)
for x, y in ((-1010, 60), (-1040, 262), (-700, -110), (-690, 420), (-320, 340), (-300, -330), (130, 200), (120, -220)):
    m.solid((x - 32, y - 32, 0), (x + 32, y + 32, 76), PLANK, top=SNOW)      # stacked crates: stand behind them

for x, y in ((-640, 60), (-505, -140), (-505, 150), (-240, 80), (-125, -100), (20, 90)):      # fuel for the dig
    prop('com_barrel_benzin', x, y, 0, 40, name='explodable_barrel', solid=(10, 10, 40))

# -- into the mountain -----------------------------------------------------------
door('adit_door', 0, 400, 0, 0, wide=112, high=112, look=MINE)
m.room('adit', (416, -72, 0), (1200, 72, 136), **MINE)
ADIT = [(620, -44, 40, 56), (780, 44, 40, 56), (940, -44, 40, 56), (1080, 44, 40, 56)]
for x, y, w, d in ADIT:
    m.solid((x - w / 2, y - d / 2, 0), (x + w / 2, y + d / 2, 44), PLANK)
door('shaft_top', 0, 1200, 0, 0, wide=112, high=112, look=MINE)
stairs('shaft', 0, 1600, 1216, (-56, 56), DEEP, 0, 136, MINE)
door('shaft_foot', 0, 1600, 0, DEEP, wide=112, high=112, look=MINE)

m.room('gallery', (1616, -320, DEEP), (2400, 320, 0), **MINE)
for x in (1840, 2140):
    for y in (-130, 130):
        m.solid((x - 36, y - 36, DEEP), (x + 36, y + 36, 0), ROCK)
GALLERY = [(1740, 0, 28, 120), (1980, -210, 28, 130), (1980, 200, 28, 130), (2060, 0, 28, 120), (2280, -200, 28, 120), (2280, 190, 28, 120)]
for x, y, w, d in GALLERY:
    m.solid((x - w / 2, y - d / 2, DEEP), (x + w / 2, y + d / 2, DEEP + 44), PLANK)
door('store_door', 1, 320, 2000, DEEP, wide=64, look=MINE)
m.room('store', (1800, 336, DEEP), (2200, 560, -64), **MINE)
door('office_door', 1, -336, 2000, DEEP, wide=64, look=MINE)
m.room('office', (1800, -560, DEEP), (2200, -336, -64), floor=PLANK, wall=PLANK, ceil=PLANK)
m.solid((2060, -540, DEEP), (2160, -500, DEEP + 34), PLANK)
papers(2, 2100, -520, DEEP + 34, 70)
m.solid((1820, 500, DEEP), (1900, 550, DEEP + 60), PLANK)
hidden_room(1, 560, 1980, (1890, 576, DEEP), (2110, 730, -64), 270, ROCK, MINE)
m.solid((1900, 690, DEEP), (1980, 724, DEEP + 30), PLANK)
prop('com_tableclock1', 1940, 706, DEEP + 30, 270)
chalk(2110, 660, DEEP + 60, 180)
for x in (2030, 2050, 2070):
    m.entity('weapon_fraggrenade', (x, 690, DEEP + 10), angles='0 0 0')

# Three charges: a box each on a stand. The place to use has to be where the player
# looks, and he looks at the box: a spot in the air above a low one is never offered.
CHARGES = [(1908, 130), (2150, 510), (1850, -510)]
for k, (x, y) in enumerate(CHARGES, 1):
    m.solid((x - 16, y - 16, DEEP), (x + 16, y + 16, DEEP + 20), PLANK)
    prop('ch_crate24x24', x - 12, y - 12, DEEP + 20, name=f'charge_box_{k}')     # the model's origin is its corner
    m.solid((x - 12, y - 12, DEEP + 20), (x + 12, y + 12, DEEP + 44), 'clip')
    m.entity('light', (x, y, DEEP + 64), radius=100, intensity=1, _color='1 0.25 0.15', **{'def': 'light_point_linear'})
    use(f'trig_charge_{k}', (x - 34, y - 34, DEEP + 26), (x + 34, y + 34, DEEP + 70), 'GER_EULE_HINT_FUSE')
    mark(f'obj_charge_{k}', x, y, DEEP + 40)

door('drift_in', 0, 2400, 0, DEEP, wide=112, high=112, look=MINE)
m.room('drift', (2416, -72, DEEP), (2900, 72, -48), **MINE)
door('drift_out', 0, 2900, 0, DEEP, wide=112, high=112, look=MINE)

# -- the cavern ------------------------------------------------------------------
m.room('cavern', (2916, -700, DEEP), (4300, 700, 260), **MINE)
door('breach_mouth', 1, 700, 3600, DEEP, wide=160, high=128, look=MINE)
m.room('breach', (3500, 716, DEEP), (3700, 1500, -40), **MINE)
door('breach_out', 1, 1500, 3600, DEEP, wide=160, high=128, look=MINE)
for lo, hi in (((2916, 520, DEEP), (3060, 700, 120)), ((2916, -700, DEEP), (3100, -540, 160)), ((4180, 480, DEEP), (4300, 700, 140)),
               ((4120, -700, DEEP), (4300, -560, 100)), ((3240, 600, DEEP), (3320, 700, 20)), ((3860, -700, DEEP), (3960, -620, 0))):
    m.solid(lo, hi, ROCK)

BELL = (3600, 0)
m.solid((BELL[0] - 150, BELL[1] - 150, DEEP), (BELL[0] + 150, BELL[1] + 150, DEEP + 16), 'ch_ground_gravel01')
prop('zombie_teleporter_pad', *BELL, DEEP + 16, name='bell')
for part in ('shaft', 'ring1', 'ring2', 'ring3', 'top'):
    prop('zombie_teleporter_mainframe_' + part, *BELL, DEEP + 16, name=f'bell_{part}')
m.solid((BELL[0] - 44, BELL[1] - 44, DEEP + 16), (BELL[0] + 44, BELL[1] + 44, DEEP + 200), 'clip')
for x, y, turn in ((3340, -170, 45), (3860, -330, 135)):
    prop('zombie_zapper_tesla_coil', x, y, DEEP, turn, name='coil', solid=(20, 20, 110))
NORTH = [(3420, 270, 150, 28), (3780, 270, 150, 28), (3600, 390, 130, 28), (3250, 420, 140, 28), (3960, 420, 140, 28),
         (3390, 590, 120, 28), (3810, 590, 120, 28)]                    # against men from the north
EAST = [(3880, -190, 28, 150), (3940, -420, 28, 140), (3860, 40, 28, 120), (4170, -160, 28, 120), (4170, -460, 28, 120)]
for x, y, w, d in NORTH + EAST:
    m.solid((x - w / 2, y - d / 2, DEEP), (x + w / 2, y + d / 2, DEEP + 44), PLANK)
m.solid((3440, -290, DEEP), (3560, -250, DEEP + 34), PLANK)             # the doctor's table

# -- the ravine --------------------------------------------------------------------
# The commissar's way to his truck. Each cross wall leaves one gap, now right, now left,
# so that he is seen, lost, and seen again.
m.room('ravine', (3000, 1516, DEEP), (4300, 4300, 760), **OUTSIDE)
for y, d, h in ((1816, 600, 190), (2416, 600, 260), (3016, 600, 210), (3616, 600, 280), (4108, 384, 230)):
    rock((3000, y - d / 2, DEEP), (3056, y + d / 2, h))
    rock((4244, y - d / 2, DEEP), (4300, y + d / 2, h - 50))
rock((3056, 1516, DEEP), (3500, 1560, 240))                          # the face the breach comes out of
rock((3700, 1516, DEEP), (4244, 1560, 200))
rock((3500, 1516, -40), (3700, 1560, 220))
rock((3056, 4250, DEEP), (4244, 4300, 260))
rock((3056, 2150, DEEP), (3940, 2230, 60))
rock((3360, 2850, DEEP), (4244, 2930, 90))
rock((3056, 3500, DEEP), (3920, 3580, 70))
RAVINE = [(3440, 1800, 150, 28), (3800, 1730, 150, 28), (4090, 1900, 150, 28), (3700, 2010, 150, 28),      # they come along y
          (3950, 2420, 28, 140), (3700, 2620, 28, 140), (3480, 2420, 28, 140), (3280, 2640, 28, 130),      # along x
          (3420, 3110, 28, 140), (3660, 3320, 28, 140), (3890, 3110, 28, 140),
          (3960, 3800, 28, 140), (3800, 4030, 28, 140)]
for x, y, w, d in RAVINE:
    m.solid((x - w / 2, y - d / 2, DEEP), (x + w / 2, y + d / 2, DEEP + 44), PLANK, top=SNOW)
for x, y in ((3200, 1950), (3820, 2340), (3580, 2760), (3200, 3330), (3560, 3010), (4120, 3950)):
    m.solid((x - 32, y - 32, DEEP), (x + 32, y + 32, DEEP + 76), PLANK, top=SNOW)
for k, (x, y, kind) in enumerate(((3120, 1700, 'red_pine_lg'), (4180, 1650, 'dead_pine_med'), (3130, 2330, 'dead_pine_lg'), (4170, 2740, 'red_pine_lg'),
                                  (4180, 3040, 'dead_pine_med'), (3130, 3420, 'red_pine_lg'), (4180, 4170, 'red_pine_xl'))):
    prop('foliage_' + kind, x, y, DEEP, 61 * k, name='tree', solid=(12, 12, 220))
for x, y in ((3590, 2500), (3780, 2720), (3780, 3210), (3520, 3240), (3700, 3760)):
    prop('com_barrel_benzin', x, y, DEEP, 40, name='explodable_barrel', solid=(10, 10, 40))
TRUCK = (3400, 3990)
prop('vehicle_bm21_mobile_cover_static', *TRUCK, DEEP, 0, name='truck', solid=(150, 52, 120))
prop('static_berlin_ger_radio', 3470, -270, DEEP + 34, 90)
prop('zombie_books_open', 3530, -270, DEEP + 34, 10)

# -- lamps -------------------------------------------------------------------------
CAGE = 'lights_cagelight_wht_on'
lamp(-1580, 500, 106, 230, '1 0.75 0.45', model=CAGE)
lamp(2000, 650, -66, 220, '1 0.75 0.45', model=CAGE)
for x in (500, 700, 900, 1120):
    lamp(x, 0, 134, 240, '1 0.8 0.55', model=CAGE)
lamp(1330, 0, 110, 260, '1 0.8 0.55')
lamp(1520, 0, 0, 260, '1 0.8 0.55')
for x in (1700, 1990, 2290):
    for y in (-200, 200):
        lamp(x, y, -2, 330, '1 0.8 0.55', model=CAGE)
lamp(2000, 450, -66, 280, '1 0.8 0.55', model=CAGE)
lamp(2000, -450, -66, 280, '1 0.8 0.55', model=CAGE)
for x in (2540, 2780):
    lamp(x, 0, -50, 240, '1 0.8 0.55', model=CAGE)
m.entity('light', (*BELL, DEEP + 130), radius=700, intensity=1.5, _color='0.35 0.65 1', targetname='bell_light', **{'def': 'light_point_linear'})
for x, y in ((3120, 0), (3300, 480), (3900, 480), (3300, -480), (3900, -480), (4180, 0)):
    lamp(x, y, 40, 480, '0.75 0.85 1', 0.8)
for y in (860, 1160, 1420):
    lamp(3600, y, -44, 240, '1 0.6 0.35', 0.8)
for y in (-40, 40):                                                   # the truck's headlights
    lamp(TRUCK[0] + 190, TRUCK[1] + y, DEEP + 60, 420, '1 0.85 0.6', 0.9)

# -- the player, his squad, the enemy -------------------------------------------------
START = (-2560, -300, 8)
m.entity('info_player_start', START, angles='0 20 0')
man('ally_ger_officer', -2460, -150, 0, 20, 'officer', script_friendname='Hptm. Reuter')
man('ally_ger_rifle', -2420, -420, 0, 60, 'squad', script_friendname='Ogfr. Lindner')
man('ally_ger_rifle', -2330, -260, 0, 40, 'squad', script_friendname='Gefr. Matthes')
man('ally_ger_rifle', -2540, -480, 0, 80, 'squad', script_friendname='Gren. Vogt')
man('ally_ger_technician', 3490, -210, DEEP, 180, 'doctor', script_friendname='Dr. Halvard')
for name, z, spots in (
        ('yard_wave_2', 0, [(480, -30), (480, 30), (560, 30), (700, -30), (700, 40), (840, -10)]),      # out of the adit
        ('gallery_wave_2', DEEP, [(2500, -30), (2500, 40), (2600, 0), (2700, -30), (2700, 40), (2800, 0)]),
        ('cavern_guard', DEEP, [(3500, 330), (3760, -210), (3900, 300), (3700, 480)]),
        ('rear_1', DEEP, [(3600, 2500), (3500, 2720), (3780, 2540)]),
        ('rear_2', DEEP, [(3800, 3040), (3740, 3200), (4000, 3400)]),
        ('rear_3', DEEP, [(3500, 3700), (3300, 3780), (3680, 3880), (3720, 4150)])):
    for k, (x, y) in enumerate(spots):
        man('enemy_rus_marksman' if k == 5 else 'enemy_rus_assault', x, y, z, 270 if y > 900 else 180, name)
man('enemy_rus_commissar', 860, 32, 0, 180, 'yard_wave_2')
man('enemy_rus_commissar', 3700, 1720, DEEP, 60, 'thief')


# The yard: one with his back to the hut gate, to learn the knife on, and two more who
# look away. Only the four on their rounds see much, and never everything at once: a
# guard who stood and watched the middle left no quiet way through.
round_of('round_a', 0, (-900, -420, 'smoke'), (-900, -40, 'pause'))
round_of('round_b', 0, (-620, 700, 'pause'), (-620, 370, 'stretch'))
round_of('round_c', 0, (-300, 230, 'pause'), (-300, -230, 'turn180'))
round_of('round_d', 0, (210, -380, 'pause'), (210, 390, 'smoke'))
for x, y, turn, way in ((-1060, 400, 0, None), (-900, -300, 90, 'round_a_1'), (-620, 640, 270, 'round_b_1'), (-300, 200, 270, 'round_c_1'),
                        (210, -340, 90, 'round_d_1'), (-460, -10, 0, None), (-780, -560, 290, None)):
    man('enemy_rus_assault', x, y, 0, turn, 'yard_guard', **({'script_noteworthy': way} if way else {}))
for x, y in ((860, 22), (1130, -22)):                                  # looking down the tunnel, as he comes
    man('enemy_rus_assault', x, y, 0, 0, 'adit_guard')
round_of('round_e', DEEP, (1930, -285, 'pause'), (1930, 285, 'turn180'))
round_of('round_f', DEEP, (2335, 285, 'smoke'), (2335, -285, 'pause'))
for x, y, turn, way in ((1930, -250, 90, 'round_e_1'), (2335, 250, 270, 'round_f_1'), (2100, -250, 180, None), (2100, 430, 50, None), (1950, -470, 200, None)):
    man('enemy_rus_assault', x, y, DEEP, turn, 'gallery_guard', **({'script_noteworthy': way} if way else {}))

# -- where things happen -----------------------------------------------------------------
m.trigger('trig_hut', (-1700, -850, 0), (-1310, 850, 90))               # the hut, and every way round it
m.trigger('trig_gate', (-1288, -850, 0), (-1060, 850, 128))
m.trigger('trig_adit', (430, -72, 0), (560, 72, 112))
m.trigger('trig_shaft', (1110, -72, 0), (1200, 72, 112))
m.trigger('trig_gallery', (1620, -200, DEEP), (1720, 200, DEEP + 112))
m.trigger('trig_cavern', (2930, -260, DEEP), (3260, 260, DEEP + 128))
m.trigger('trig_breach', (3500, 900, DEEP), (3700, 1060, DEEP + 128))
m.trigger('trig_rear_1', (3056, 1640, DEEP), (4244, 1760, DEEP + 128))
m.trigger('trig_rear_2', (3940, 2150, DEEP), (4244, 2330, DEEP + 128))
m.trigger('trig_rear_3', (3056, 2850, DEEP), (3360, 3030, DEEP + 128))
for k, (x, y) in enumerate(((4110, 2320), (3180, 3020), (4090, 3680), (3640, 3930)), 1):
    mark(f'flight_{k}', x, y, DEEP)
for k, (x, y) in enumerate(((3980, 2060), (3400, 2720), (3900, 3400)), 1):
    mark(f'rear_goal_{k}', x, y, DEEP)
for name, x, y, z in (('obj_hut', -1580, 490, 40), ('obj_yard', -620, 0, 48), ('obj_shaft', 1680, 60, DEEP + 48), ('obj_adit', 490, 0, 0),
                      ('obj_doctor', 3240, 0, DEEP + 48), ('obj_truck', *TRUCK, DEEP + 60), ('obj_disc', *TRUCK, DEEP + 12),
                      ('squad_hut', -1840, 440, 0), ('squad_gate', -1180, 20, 0), ('squad_yard', -700, 60, 0), ('squad_adit', 250, 0, 0),
                      ('squad_shaft', 1060, 0, 0), ('squad_gallery', 1800, 0, DEEP), ('squad_cavern', 3560, 180, DEEP),
                      ('soviet_yard_back', 0, 0, 0),
                      ('soviet_gallery', 2160, 0, DEEP), ('soviet_cavern', 3600, 260, DEEP)):
    mark(name, x, y, z)
for x, y, z in ((-1540, 565, 4), (2140, 380, DEEP + 4), (3330, -300, DEEP + 4), (3700, -260, DEEP + 4)):
    m.entity('weapon_mp44', (x, y, z + 8), angles='0 90 0')
for x, y, z in ((-2000, 0, 130), (-800, 0, 130), (-1580, 500, 70), (800, 0, 90), (1700, 0, -90), (2000, 450, -120), (2000, -450, -120),
                (2660, 0, -110), (3300, 0, -60), (3600, 1100, -110), (3650, 1900, -80), (3650, 2560, -80), (3700, 3960, -60)):
    m.entity('reflection_probe', (x, y, z))

# -- paths for the soldiers ----------------------------------------------------------------
walk((-2640, -850), (-1300, 850), 0, 180)
walk((-1288, -850), (340, 850), 0, 180)
walk((-1688, 392), (-1472, 588), 0)
for name in ('adit', 'gallery', 'store', 'office', 'drift', 'breach'):
    r = next(r for r in m.rooms if r.name == name)
    walk(r.lo[:2], r.hi[:2], r.lo[2])
walk((2916, -700), (4300, 700), DEEP, 150)
walk((3056, 1560), (4244, 4250), DEEP, 130)
door_points()
cover_points(YARD + ADIT, 0)
cover_points(GALLERY + NORTH + EAST + RAVINE, DEEP)

if __name__ == '__main__':
    finish('ger_eule', (START[0], START[1], 40))
