# SPDX-License-Identifier: GPL-3.0-or-later
"""ger_bunker.py - mission 1, "Fuehrerbunker, Berlin, 30 April 1945".

    python tools/maps/ger_bunker.py       writes src/map_source/ger_bunker.map

What is real and what is ours. Measured drawings of the bunker do not survive;
the two upper levels follow what is known (sources: see EXP-WWII's
make_berlin.py, Wikipedia "Fuehrerbunker" and "Vorbunker", Trevor-Roper): the
older, higher Vorbunker in the east; a stair at right angles down to the lower
bunker; there a central passage halved by a partition, small rooms on both
sides, generator and switchboard on the right as one enters; at the far end a
gas lock and the emergency stair to the Chancellery garden. The rooms are wider
than they were, so that men can fight in them. The laboratory beneath it is
the campaign's invention.

Plan (north up, not to scale):

      [archive]--[ LABORATORY: the Bell ]            z -320
           ^ Soviet tunnel        ^ secret stair, behind the generator
                                  |
  GARDEN  <stair<[lock][ conference | lounge ]>stair>[ VORBUNKER ]>stair>[ministry]
  z 256                    z 0                          z 96               z 352
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pieces import *                                                  # noqa: E402,F403

LOW, UPPER, STREET, LAB = 0, 96, 256, -320                 # floor heights
MINISTRY = 352

OLD = dict(floor='ch_concrete_floor01', wall='ch_concretewall07', ceil='ch_concrete_ceiling_01')
TILED = dict(floor='ch_tile_floor02', wall='bunker_wallcolor', ceil='ch_concrete_ceiling_01')
SCIENCE = dict(floor='me_floorsmoothconcrete', wall='icbm_concrete1', ceil='icbm_concrete1')
OPEN = dict(floor='ch_ground_dirt02', wall='sky_aftermath', ceil='sky_aftermath')

m.world = {
    'ambient': '0.06', '_color': '0.75 0.8 0.9', 'diffusefraction': '0.4', 'contrastGain': '.25',
    'sundirection': '-28 210 0', 'sunlight': '.7', 'suncolor': '1 0.62 0.38',      # through the smoke
    'sundiffusecolor': '0.55 0.45 0.45', 'sunRadiosity': '1',
}


# -- the Vorbunker: old, damp, crowded ---------------------------------------
m.room('vor_passage', (528, -80, UPPER), (1200, 80, 224), **OLD)
m.room('vor_kitchen', (560, 96, UPPER), (800, 288, 224), **TILED)
m.room('vor_store', (816, 96, UPPER), (1040, 288, 224), **OLD)
m.room('vor_quarters', (560, -288, UPPER), (1040, -96, 224), **OLD)
door('vor_door_kitchen', 1, 80, 680, UPPER, look=OLD)
door('vor_door_store', 1, 80, 928, UPPER, look=OLD)
door('vor_door_quarters_w', 1, -96, 660, UPPER, look=OLD)
door('vor_door_quarters_e', 1, -96, 940, UPPER, look=OLD)
door('vor_door_lock', 0, 1200, 0, UPPER, look=OLD)
m.room('vor_lock', (1216, -48, UPPER), (1312, 48, 224), **OLD)
stairs('ministry_stair', 0, 1312, 1696, (-48, 48), UPPER, MINISTRY, 480, OLD)
door('ministry_door', 0, 1696, 0, MINISTRY, look=OLD)
m.room('ministry_cellar', (1712, -240, MINISTRY), (2096, 240, 496), **OLD)

for x in (700, 780):                                       # beds, and the dining table in the passage
    m.solid((x, -280, UPPER), (x + 64, -200, UPPER + 40), 'ch_plaster02')
m.solid((820, -24, UPPER), (980, 24, UPPER + 32), 'ch_plaster02')
m.solid((580, 240, UPPER), (780, 280, UPPER + 40), 'ch_tile_floor05')
prop('static_berlin_metal_desk', 990, -260, UPPER, 90, solid=(34, 18, 32))
radio('radio_quarters', 990, -260, UPPER + 32, 90)         # where the Goebbels family lived in the last days

# -- the stair at right angles, and the lower bunker ---------------------------
stairs('middle_stair', 0, 336, 512, (-48, 48), LOW, UPPER, 224)
door('middle_door_top', 0, 512, 0, UPPER, look=OLD)
door('steel_door', 0, 320, 0, LOW, high=112)
m.room('lounge', (-144, -80, LOW), (320, 80, 128), **BARE)
door('partition', 0, -160, 0, LOW, wide=64)
m.room('conference', (-640, -80, LOW), (-160, 80, 128), **BARE)

m.room('generator', (80, 96, LOW), (320, 320, 128), **BARE)
m.room('switchboard', (-144, 96, LOW), (64, 256, 128), **BARE)
m.room('doctor', (-400, 96, LOW), (-160, 256, 128), **TILED)
m.room('guard_room', (-640, 96, LOW), (-416, 256, 128), **BARE)
m.room('map_room', (-400, -272, LOW), (-160, -96, 128), **BARE)
m.room('private_rooms', (-144, -272, LOW), (320, -96, 128), **TILED)
for name, y, x in (('generator', 80, 200), ('switchboard', 80, -40), ('doctor', 80, -280), ('guard_room', 80, -528),
                   ('map_room', -96, -280), ('private_rooms', -96, 88)):
    door(f'door_{name}', 1, y, x, LOW)

m.solid((-336, -216, LOW), (-224, -152, 34), 'ch_plaster02')                       # the map table
m.solid((-480, -20, LOW), (-360, 20, 34), 'ch_plaster02')                          # the conference table
m.solid((240, 130, LOW), (312, 260, 16), 'ch_concrete_base_01')                    # the diesel's bed
m.solid((250, 145, 16), (302, 245, 64), 'me_blue_metal_wall')                      # the diesel
prop('zombie_power_lever', 246, 195, 30, 180)
prop('zombie_difference_engine', -100, 224, LOW, 270, solid=(30, 20, 72))
radio('radio_switchboard', 0, 236, 34, 270)
m.solid((-30, 216, LOW), (30, 252, 34), 'ch_plaster02')
prop('zombie_beaker_med', -200, 240, 34)
m.solid((-240, 220, LOW), (-170, 252, 34), 'ch_tile_floor05')

# -- gas lock, emergency stair, garden -----------------------------------------
door('lock_door_in', 0, -656, 0, LOW)
m.room('gas_lock', (-752, -48, LOW), (-656, 48, 128), **BARE)
stairs('garden_stair', 0, -752, -1136, (-48, 48), LOW, STREET, 384)
m.room('exit_block', (-1232, -48, STREET), (-1136, 48, 384), **BARE)
door('garden_door', 0, -1248, 0, STREET, wide=64)
m.room('garden', (-3040, -960, STREET), (-1248, 960, 1280), **OPEN)

RUIN, EARTH, BLOCK = 'ch_concretewall09', 'ch_ground_dirt03', 'ch_rubble_conc01'
for x, y, w, d, h in (                                     # what is left of the Chancellery and its walls
        (-1290, -540, 40, 420, 420), (-1290, 560, 40, 400, 360), (-1290, 160, 40, 220, 260), (-1290, -170, 40, 200, 300),
        (-2150, 930, 1700, 30, 300), (-2150, -930, 1700, 30, 340), (-3010, 0, 30, 1880, 240)):
    m.solid((x - w / 2, y - d / 2, STREET), (x + w / 2, y + d / 2, STREET + h), RUIN)
# The Soviets come from the west (low x), so cover has to run along y: x, y, width in x, length in y.
COVER = [(-1580, -160, 24, 180), (-1580, 160, 24, 180), (-1680, 0, 24, 180),          # the squad's line before the door
         (-1540, -350, 24, 110), (-1540, 350, 24, 110), (-1780, -340, 28, 128), (-1780, 340, 28, 128),
         (-2000, -120, 28, 140), (-2000, 190, 28, 140), (-2140, -480, 28, 140), (-2160, 500, 28, 140),
         (-2380, 20, 30, 180), (-2420, -330, 30, 140), (-2420, 360, 30, 140)]
for x, y, w, d in COVER:                                   # breastworks a man can shoot over
    m.solid((x - w / 2, y - d / 2, STREET), (x + w / 2, y + d / 2, STREET + 44), BLOCK)
for y in (-272, 272):                                      # high enough to stand behind
    m.solid((-1600, y - 22, STREET), (-1556, y + 22, STREET + 88), RUIN)
for x, y, r in ((-1850, -640, 60), (-1900, 660, 70), (-2300, -720, 60), (-2650, 160, 80), (-2620, -480, 70)):
    m.solid((x - r, y - r, STREET), (x + r, y + r, STREET + 20), EARTH, top=EARTH)     # thrown-up earth
    m.solid((x - r / 2, y - r / 2, STREET + 20), (x + r / 2, y + r / 2, STREET + 38), EARTH)
for x, y in ((-1400, -100), (-1400, 100)):                 # the round tower's stump, and a wall for the squad
    m.solid((x - 20, y - 20, STREET), (x + 20, y + 20, STREET + 52), RUIN)
m.entity('light', (-1184, 0, STREET + 100), radius=260, intensity=1, _color='1 0.5 0.3', **{'def': 'light_point_linear'})

# -- what hung there ------------------------------------------------------------
# The real bunker had bare walls, so only the switchboard, the kitchen and the engine
# room carry the working notices of 1943; the public ones hang in the ministry.
poster('feind', 64, 170, 64, 180)
poster('kohlenklau', 80, 250, 64, 0)
poster('kohlenklau', 560, 150, UPPER + 64, 0)
for look, y in (('muetter', -170), ('opfern', -100), ('wehrmacht', 100), ('jugend', 170)):
    poster(look, 2096, y, MINISTRY + 66, 180)
poster('herberge', 1900, 240, MINISTRY + 66, 270)
m.solid((-1346, 70, STREET), (-1318, 98, STREET + 30), 'ch_plaster02')              # the sentry's wireless
radio('radio_garden', -1332, 84, STREET + 30, 180)

# Somebody meant to sit the war out behind the private rooms. The clue is the music: his
# wireless has a battery and plays on when the power fails; and nobody burns coal here.
hidden_room(1, -288, 180, (60, -440, LOW), (300, -288, 128), 90, 'bunker_wallcolor', OLD, mark=False)
poster('kohlenklau', 236, -272, 64, 90)
m.solid((70, -430, LOW), (134, -350, 18), 'ch_plaster02')                           # his cot
prop('static_berlin_metal_desk', 270, -390, LOW, 90, solid=(18, 34, 32))
radio('radio_hidden', 270, -410, LOW + 32, 180)
papers(1, 268, -372, LOW + 32, 20)
prop('com_tableclock1', 270, -346, LOW + 32, 200)
m.entity('weapon_ger_blitz', (180, -412, LOW + 12), angles='0 90 0')

# -- the laboratory ----------------------------------------------------------
door('secret_door', 1, 320, 200, LOW, wide=64)
stairs('secret_stair', 1, 816, 336, (152, 248), LAB, LOW, 128, SCIENCE)
door('lab_door', 1, 816, 200, LAB, wide=64, high=112, look=SCIENCE)
m.room('laboratory', (-480, 832, LAB), (800, 1760, -32), **SCIENCE)
door('archive_door', 0, -496, 1040, LAB, look=SCIENCE)
m.room('archive', (-752, 912, LAB), (-496, 1168, -160), **OLD)
door('tunnel_mouth', 0, -496, 1500, LAB, wide=112, high=112, look=OLD)
m.room('tunnel', (-1520, 1420, LAB), (-496, 1580, -176), floor='ch_ground_gravel01', wall='ch_concretewall10', ceil='ch_concretewall10')

BELL = (160, 1296)                                         # the machine in the middle of it all
m.solid((BELL[0] - 150, BELL[1] - 150, LAB), (BELL[0] + 150, BELL[1] + 150, LAB + 16), 'ch_concrete_base_01')
prop('zombie_teleporter_pad', *BELL, LAB + 16, name='bell')
for part in ('shaft', 'ring1', 'ring2', 'ring3', 'top'):
    prop('zombie_teleporter_mainframe_' + part, *BELL, LAB + 16, name=f'bell_{part}')
m.solid((BELL[0] - 44, BELL[1] - 44, LAB + 16), (BELL[0] + 44, BELL[1] + 44, LAB + 200), 'clip')
for x, y, turn in ((-60, 1076, 45), (380, 1076, 135), (380, 1516, 225), (-60, 1516, 315)):
    prop('zombie_zapper_tesla_coil', x, y, LAB, turn, name='coil', solid=(20, 20, 110))
prop('zombie_teleporter_control_panel', 160, 1010, LAB, 90, name='bell_panel', solid=(36, 18, 48))
for x, y, turn in ((620, 1000, 0), (620, 1240, 0), (620, 1480, 0)):
    prop('zombie_lab_cage', x + 60, y, LAB, turn, solid=(36, 36, 80))
for x, y in ((-300, 960), (-300, 1230), (520, 1640), (-160, 1690)):          # benches: cover, and something to look at
    m.solid((x - 60, y - 20, LAB), (x + 60, y + 20, LAB + 40), 'ch_tile_floor05')
    prop('zombie_beaker_small', x - 30, y, LAB + 40)
    prop('zombie_books_open', x + 20, y, LAB + 40, 30)
prop('zombie_beaker_brain', -300, 960, LAB + 40)
for k in range(3):
    m.solid((-720, 940 + 72 * k, LAB), (-620, 964 + 72 * k, LAB + 84), 'ch_plaster02')    # shelves
prop('zombie_books_old5', -600, 1130, LAB, solid=(20, 16, 20))
use('trig_archive', (-640, 1090, LAB), (-560, 1168, LAB + 72), 'GER_BUNKER_HINT_FILES')

# -- lamps ---------------------------------------------------------------------
CAGE = 'lights_cagelight_wht_on'
for x in (600, 820, 1060):
    lamp(x, 0, 222, 280, model=CAGE)
for x, y in ((680, 190), (928, 190), (680, -190), (930, -190)):
    lamp(x, y, 222, 240, model=CAGE)
lamp(1264, 0, 222, 200, '1 0.3 0.2')
lamp(1880, 0, 490, 420, '1 0.55 0.35')
for x in (-560, -400, -240, -60, 100, 250):
    lamp(x, 0, 126, 230, model=CAGE)
for x, y in ((-528, 176), (-280, 176), (-40, 176), (190, 200), (-280, -184), (0, -184), (200, -184)):
    lamp(x, y, 126, 230, model=CAGE)
lamp(420, 0, 200, 260)
lamp(180, -364, 126, 210, '1 0.75 0.45', model=CAGE)
lamp(-704, 0, 126, 200, '1 0.3 0.2')
lamp(-940, 0, 340, 320, '1 0.7 0.5')
lamp(200, 430, 110, 240, '0.5 0.8 1')
lamp(200, 700, -60, 300, '0.5 0.8 1')
for x in (-300, 0, 330, 640):
    for y in (980, 1296, 1620):
        lamp(x, y, -36, 420, '0.72 0.88 1', 0.9, 'lights_indlight_on')
m.entity('light', (BELL[0], BELL[1], LAB + 130), radius=520, intensity=1.4, _color='0.35 0.65 1', targetname='bell_light',
         **{'def': 'light_point_linear'})
lamp(-624, 1040, -166, 260, '1 0.8 0.55')
for x in (-700, -1000, -1300):
    lamp(x, 1500, -180, 260, '1 0.55 0.3', 0.7)

# -- moving parts ---------------------------------------------------------------
STEEL = 'me_blue_metal_wall'
m.entity('script_brushmodel', spawnflags='1', targetname='secret_panel', brushes=[((168, 322, LOW), (232, 334, 96), 'ch_concretewall03')])
# A raised gate waits above the ceiling; without a housing it would hang in the
# void outside the map, which the compiler calls a leak.
m.solid((-656, -48, 144), (-640, 48, 212), 'caulk')
m.solid((1200, -48, 240), (1216, 48, 308), 'caulk')
m.entity('script_brushmodel', spawnflags='1', targetname='garden_gate', brushes=[((-654, -28, 100), (-642, 28, 196), STEEL)])
m.entity('script_brushmodel', spawnflags='1', targetname='vor_gate', brushes=[((1202, -28, UPPER + 100), (1214, 28, UPPER + 196), STEEL)])

# -- the player, his squad, the enemy ----------------------------------------------
m.entity('info_player_start', (1000, -150, UPPER + 8), angles='0 150 0')
man('ally_ger_officer', -300, -60, LOW, 180, 'officer', script_friendname='Hptm. Reuter')
man('ally_ger_rifle', 760, 40, UPPER, 180, 'squad', script_friendname='Ogfr. Lindner')
man('ally_ger_rifle', 860, 56, UPPER, 180, 'squad', script_friendname='Gefr. Matthes')
man('ally_ger_rifle', 620, -50, UPPER, 180, 'squad', script_friendname='Gren. Vogt')
man('ally_ger_technician', 60, 1010, LAB, 0, 'doctor', script_friendname='Dr. Halvard')
man('ally_ger_technician', 480, 1240, LAB, 180, 'lab_guard', script_friendname='Uffz. Brandt')
for wave, spots in enumerate((
        [(-2900, -500), (-2900, -250), (-2900, 0), (-2900, 250), (-2900, 500)],
        [(-2900, -700), (-2900, -420), (-2900, 120), (-2900, 420), (-2900, 700), (-2800, -120)],
        [(-2900, -800), (-2900, -350), (-2900, -60), (-2900, 330), (-2900, 800), (-2800, -600), (-2800, 200)]), 1):
    for k, (x, y) in enumerate(spots):
        man('enemy_rus_marksman' if k == 4 else 'enemy_rus_commissar' if (wave, k) == (3, 5) else 'enemy_rus_assault', x, y, STREET, 0, f'garden_wave_{wave}')
for k, (x, y) in enumerate(((1800, -160), (1800, 0), (1800, 160), (1950, -160), (1950, 0), (1950, 160), (2050, 80))):
    man('enemy_rus_assault', x, y, MINISTRY, 180, 'ministry_wave')
    man('enemy_rus_assault', x, y, MINISTRY, 180, 'blackout_wave')
for k, (x, y) in enumerate(((1760, -100), (1760, 100), (1880, -80), (1880, 80), (2010, -90), (2010, 0))):
    man({3: 'enemy_rus_commissar', 5: 'enemy_rus_marksman'}.get(k, 'enemy_rus_assault'), x, y, MINISTRY, 180, 'ministry_wave_2')
for wave in (1, 2, 3):
    for k in range(6):
        man('enemy_rus_assault', -1480 + 90 * k + 20 * wave, 1450 + 100 * (k % 2), LAB, 0, f'tunnel_wave_{wave}')

# -- where things happen -------------------------------------------------------------
m.trigger('trig_conference', (-420, -80, LOW), (-160, 80, 96))
m.trigger('trig_garden', (-1500, -300, STREET), (-1262, 300, STREET + 128))
m.trigger('trig_back_inside', (-620, -80, LOW), (-520, 80, 96))
m.trigger('trig_lounge', (-120, -80, LOW), (100, 80, 96))
m.trigger('trig_lab', (80, 834, LAB), (320, 930, LAB + 96))
use('trig_generator', (222, 150, 56), (282, 240, 100), 'GER_BUNKER_HINT_GENERATOR')
use('trig_panel', (110, 960, LAB + 40), (210, 1040, LAB + 80), 'GER_BUNKER_HINT_PANEL')
m.trigger('trig_bell', (BELL[0] - 76, BELL[1] - 76, LAB + 16), (BELL[0] + 76, BELL[1] + 76, LAB + 110))     # walking into it is enough
for name, x, y, z in (('obj_conference', -300, 0, 48), ('obj_garden', -1440, 0, STREET + 48), ('obj_inside', -580, 0, 48),
                      ('obj_generator', 250, 195, 70), ('obj_lab', 200, 880, LAB + 48), ('obj_panel', 160, 1000, LAB + 48),
                      ('obj_bell', BELL[0], BELL[1], LAB + 70), ('obj_archive', -600, 1130, LAB + 40), ('doctor_place', 60, 1010, LAB),
                      ('squad_garden', -1440, 60, STREET), ('squad_lounge', 60, 0, LOW), ('squad_lab', 60, 1180, LAB),
                      ('soviet_garden_far', -2200, 0, STREET), ('soviet_garden_near', -2020, 0, STREET), ('soviet_lounge_goal', 0, 0, LOW), ('soviet_lab_goal', 100, 1200, LAB)):
    mark(name, x, y, z)
for x, y, z in ((640, -150, UPPER + 4), (-600, 200, LOW + 4), (-1440, -60, STREET + 4), (-1440, 80, STREET + 4), (300, 900, LAB + 4), (560, 1590, LAB + 4)):
    m.entity('weapon_mp44', (x, y, z + 8), angles='0 90 0')
for x, y, z in ((800, 0, 180), (-300, 0, 90), (0, 0, 90), (200, 200, 90), (-2000, 0, 500), (160, 1100, -150), (-900, 1500, -240), (1900, 0, 430)):
    m.entity('reflection_probe', (x, y, z))

# -- paths for the soldiers ---------------------------------------------------------
for name in ('vor_passage', 'vor_kitchen', 'vor_store', 'vor_quarters', 'vor_lock', 'ministry_cellar', 'lounge', 'conference', 'generator',
             'switchboard', 'doctor', 'guard_room', 'map_room', 'private_rooms', 'gas_lock', 'exit_block', 'laboratory', 'archive', 'tunnel'):
    r = next(r for r in m.rooms if r.name == name)
    walk(r.lo[:2], r.hi[:2], r.lo[2])
for x in (-1350, -1440):                                   # out between the two blocks beside the garden door
    node(x, 0, STREET)
walk((-2980, -900), (-1320, 900), STREET, 190)
door_points()
cover_points(COVER, STREET)

if __name__ == '__main__':
    finish('ger_bunker', (1000, -150, UPPER + 40))
