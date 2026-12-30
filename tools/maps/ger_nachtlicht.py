# SPDX-License-Identifier: GPL-3.0-or-later
"""ger_nachtlicht.py - mission 6, "Berlin, 30 April 1945, one hour earlier".

    python tools/maps/ger_nachtlicht.py        writes src/map_source/ger_nachtlicht.map

The same bunker on the same day, so the walls are mission 1's own: this file takes
them over, sends everybody home and adds the railway station at the end of the tunnel,
where the Soviets keep a machine of their own. It is a raid: through the tunnel, three
charges in any order while that machine brings more men, and back; then alone up the
secret stair and past the younger squad, who hold the bunker as they did in mission 1. (The north-south line of the S-Bahn did
run under this quarter; this station and its tunnel to the laboratory are invented.)

      [ STATION: their machine ]<tunnel>[ LABORATORY: the Bell ]>secret stair>[ the engine ]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ger_bunker import *                                              # noqa: E402,F403


def stays(keys):
    """Walls' furniture and lamps stay; people, tasks and the paths upstairs go."""
    kind = keys['classname']
    if kind.startswith('node_'):
        x, y, z = map(float, keys['origin'].split())
        # the laboratory, the stair, and the lower bunker between its two steel doors
        return z < -10 or z < 60 and -640 < x < 318 and -290 < y < 340
    if keys.get('targetname') == 'hidden_panel':                      # mission 1's own hidden room is out of reach here
        return False
    return not kind.startswith(('actor_', 'trigger_', 'info_player', 'weapon_', 'script_origin'))


m.entities = [e for e in m.entities if stays(e[0])]
# Nothing here is under the sky, and the garden's sun would light the men from one side only.
m.world.update(ambient='0.16', _color='0.75 0.85 1', sunlight='0', sunRadiosity='0')
m.solid((322, -28, LOW), (334, 28, 112), STEEL)                        # shut: the way up to the Vorbunker, and out to the garden
m.solid((-654, -28, LOW), (-642, 28, 96), STEEL)

# -- the station ------------------------------------------------------------------------
STATION = dict(floor='me_floorsmoothconcrete', wall='jeepride_tunneltile_shiny', ceil='icbm_tunnelwall')
TUNNEL = dict(floor='ch_ground_gravel01', wall='ch_concretewall10', ceil='ch_concretewall10')


def box(x, y, w, d, h, look, z=LAB):
    m.solid((x - w / 2, y - d / 2, z), (x + w / 2, y + d / 2, z + h), look)


door('station_door', 0, -1536, 1500, LAB, wide=112, high=112, look=OLD)
m.room('station', (-3400, 1080, LAB), (-1536, 1920, -40), **STATION)
for y in (1660, 1820):
    for side in (-28, 28):
        m.solid((-3400, y + side - 2, LAB), (-1536, y + side + 2, LAB + 4), 'ch_metal_rusty_01')
PILLARS = [(x, y) for x in (-2620, -2260, -1900) for y in (1210, 1570)] + [(-3280, 1570)]
for x, y in PILLARS:
    box(x, y, 36, 36, 280, 'icbm_concrete1')
for x, model in ((-2420, 'open'), (-1800, 'closed')):
    prop('com_prop_rail_woodboxcar_' + model, x, 1826, LAB, 0, solid=(188, 53, 161))
poster('raeder', -2080, 1080, LAB + 120, 90, wide=192, high=24)        # both are the railway's own
poster('feind', -1700, 1080, LAB + 66, 90, wide=30, high=42)
poster('kohlenklau', -2440, 1080, LAB + 66, 90)
THEIRS = (-2950, 1300)
box(*THEIRS, 300, 300, 16, PLANK := 'ch_woodplank01')                    # knocked together, but it turns
prop('zombie_teleporter_pad', *THEIRS, LAB + 16, name='their_bell')
for part in ('shaft', 'ring1', 'ring2', 'ring3', 'top'):
    prop('zombie_teleporter_mainframe_' + part, *THEIRS, LAB + 16, name='their_ring' if part.startswith('ring') else 'their_bell')
box(*THEIRS, 88, 88, 184, 'clip', LAB + 16)
CHARGES = [(-2080, 1130), (-2560, 1700), (-2770, 1230)]                 # transformer, siding, ring
for k, (x, y) in enumerate(CHARGES, 1):
    box(x, y, 40, 30, 40, 'me_blue_metal_wall')
    prop('ch_crate24x24', x - 12, y - 12, LAB + 40, name=f'charge_box_{k}')
    use(f'trig_charge_{k}', (x - 24, y - 24, LAB + 44), (x + 24, y + 24, LAB + 80), 'GER_NACHTLICHT_HINT_CHARGE')
    mark(f'obj_charge_{k}', x, y, LAB + 58)
    m.entity('light', (x, y, LAB + 130), radius=240, intensity=1, _color='1 0.35 0.2', **{'def': 'light_point_linear'})
ACROSS = [(-1720, 1390, 28, 120), (-1740, 1640, 28, 110), (-2010, 1440, 28, 130), (-2170, 1660, 28, 110), (-2420, 1230, 28, 130), (-2420, 1500, 28, 120),
          (-2720, 1540, 28, 120), (-3180, 1500, 28, 110), (-3240, 1720, 28, 130)]
ALONG = [(-2000, 1690, 120, 28), (-2300, 1360, 130, 28), (-2560, 1400, 120, 28), (-1840, 1260, 120, 28)]
for x, y, w, d in ACROSS + ALONG:
    box(x, y, w, d, 44, PLANK)
for x, y in ((-2120, 1530), (-2330, 1640), (-2500, 1300), (-3080, 1560), (-1660, 1180)):
    prop('com_barrel_benzin', x, y, LAB, 40, name='explodable_barrel', solid=(10, 10, 40))
# Where the chalk comes from.
hidden_room(1, 1064, -1860, (-1960, 900, LAB), (-1760, 1064, LAB + 128), 90, 'jeepride_tunneltile_shiny', TUNNEL)
box(-1900, 930, 70, 34, 30, PLANK)
prop('com_tableclock1', -1916, 930, LAB + 30, 90)
chalk(-1860, 900, LAB + 62, 90)
m.entity('weapon_ger_blitz', (-1800, 960, LAB + 12), angles='0 60 0')
lamp(-1860, 980, LAB + 126, 220, '1 0.75 0.45', model=CAGE)
door('rails_mouth', 0, -3416, 1740, LAB, wide=200, high=160, look=TUNNEL)
m.room('rails_west', (-4100, 1630, LAB), (-3416, 1850, -140), **TUNNEL)
door('service_mouth', 1, 1920, -2090, LAB, wide=128, high=112, look=TUNNEL)
m.room('service', (-2170, 1936, LAB), (-2010, 2520, -176), **TUNNEL)
# Rock that lies in the tunnel once their machine has gone up; hidden until then.
m.entity('script_brushmodel', spawnflags='1', targetname='cave_in', brushes=[((-660, 1421, LAB + 1), (-540, 1579, -177), 'jeepride_rockwall_01')])

for x in (-1760, -2120, -2480, -2840, -3200):
    lamp(x, 1450, -42, 440, '0.8 0.9 1', 1.1, 'lights_cagelight_wht_on')
    lamp(x, 1760, -42, 360, '1 0.8 0.55', .7)
m.entity('light', (*THEIRS, LAB + 130), radius=560, intensity=1.6, _color='1 0.25 0.15', targetname='their_light', **{'def': 'light_point_linear'})
for x in (-3600, -3900):
    lamp(x, 1740, -150, 260, '1 0.55 0.3', .8)
for y in (2080, 2360):
    lamp(-2090, y, -180, 240, '1 0.55 0.3', .8)

# -- the player, his squad, the enemy ------------------------------------------------------
START = (160, 1080, LAB + 8)
m.entity('info_player_start', START, angles='0 145 0')
man('ally_ger_officer', 250, 1010, LAB, 200, 'officer', script_friendname='Hptm. Reuter')
man('ally_ger_rifle', 340, 1080, LAB, 190, 'squad', script_friendname='Ogfr. Lindner')
man('ally_ger_rifle', 380, 1200, LAB, 180, 'squad', script_friendname='Gefr. Matthes')
man('ally_ger_rifle', -40, 1190, LAB, 180, 'squad', script_friendname='Gren. Vogt')
man('ally_ger_technician', 60, 1010, LAB, 0, 'doctor', script_friendname='Dr. Halvard')
for name, turn, spots in (
        ('lab_wave_1', 0, [(-1100, 1460), (-1100, 1540), (-1200, 1500), (-1300, 1460), (-1300, 1540), (-1400, 1500), (-1480, 1460)]),
        ('station_guard', 0, [(-2090, 1300), (-2230, 1470), (-2500, 1180), (-2660, 1400), (-2860, 1600), (-3120, 1640), (-2520, 1580)]),
        ('station_wave_1', 0, [(-3560, 1690), (-3560, 1790), (-3680, 1690), (-3680, 1790), (-3800, 1740), (-3920, 1740)]),
        ('arrivals', 0, [(-2830, 1290), (-2850, 1400), (-2930, 1425)]),       # they step off their own machine
        ('station_wave_3', 0, [(-3560, 1690), (-3560, 1790), (-3680, 1740), (-3800, 1690), (-2090, 2100), (-2130, 2240), (-2050, 2240)])):
    for k, (x, y) in enumerate(spots):
        man('enemy_rus_marksman' if k == 5 else 'enemy_rus_assault', x, y, LAB + 16 * (name == 'arrivals'), turn, name)

man('enemy_rus_commissar', -2800, 1580, LAB, 0, 'station_guard')

# The bunker upstairs, as it was in mission 1: themselves, an hour younger. Nobody there looks
# back for long: Reuter walks up and down the passage, and Keller holds the steel door.
man('ally_ger_officer', 200, -40, LOW, 180, 'past_self', script_friendname='Hptm. Reuter', script_noteworthy='past_a_1')
round_of('past_a', LOW, (240, -40, 'pause'), (-100, -40, None), (-420, 50, 'pause'), (-100, -40, None))
man('ally_ger_rifle', 285, 20, LOW, 0, 'past_self', script_friendname='Fw. Keller')
man('ally_ger_rifle', -330, -50, LOW, 180, 'past_self', script_friendname='Ogfr. Lindner')
man('ally_ger_rifle', 240, -190, LOW, 180, 'past_self', script_friendname='Gefr. Matthes', script_noteworthy='past_b_0')
round_of('past_b', LOW, (-100, -190, 'smoke'), (280, -190, 'pause'))
use('trig_battery', (-124, 174, 34), (-76, 202, 66), 'GER_NACHTLICHT_HINT_BATTERY')

# -- where things happen -----------------------------------------------------------------------
m.trigger('trig_tunnel', (-700, 1420, LAB), (-560, 1580, LAB + 112))
m.trigger('trig_station', (-1700, 1300, LAB), (-1550, 1700, LAB + 112))
m.trigger('trig_back', (-460, 1340, LAB), (-200, 1660, LAB + 112))
m.trigger('trig_behind', (152, 390, -110), (248, 500, 60))
m.trigger('trig_bell', (BELL[0] - 76, BELL[1] - 76, LAB + 16), (BELL[0] + 76, BELL[1] + 76, LAB + 110))
use('trig_wall', (172, 340, 36), (228, 366, 76), 'GER_NACHTLICHT_HINT_WALL')
use('trig_engine', (222, 150, 56), (282, 240, 100), 'GER_NACHTLICHT_HINT_ENGINE')
m.trigger('trig_choice', (80, 834, LAB), (320, 930, LAB + 96))
use('trig_break', (110, 960, LAB + 40), (210, 1040, LAB + 80), 'GER_NACHTLICHT_HINT_BREAK')
for name, x, y, z in (('obj_station', -1640, 1500, LAB + 48), ('obj_back', -330, 1500, LAB + 48), ('obj_wall', 200, 352, 56),
                      ('obj_engine', 250, 195, 70), ('obj_battery', -100, 184, 48), ('obj_behind', 200, 440, -20), ('obj_break', 160, 1000, LAB + 60), ('obj_bell', *BELL, LAB + 70), ('doctor_place', 60, 1010, LAB),
                      ('squad_lab', 60, 1110, LAB), ('squad_station', -1800, 1480, LAB), ('squad_station_2', -2360, 1420, LAB),
                      ('soviet_tunnel', -900, 1500, LAB), ('soviet_station', -2360, 1440, LAB), ('tunnel_mouth', -520, 1500, LAB + 60), ('obj_down', 200, 880, LAB + 8)):
    mark(name, x, y, z)
papers(1, -1620, 1130, LAB, 40)
papers(2, 560, 1500, LAB, 10)
for x, y, z in ((300, 900, LAB + 4), (560, 1590, LAB + 4), (-1620, 1300, LAB + 4), (-2660, 1130, LAB + 4)):
    m.entity('weapon_mp44', (x, y, z + 8), angles='0 90 0')
for x, y, z in ((300, 960, LAB + 4), (-1590, 1380, LAB + 4), (-2300, 1140, LAB + 4)):
    m.entity('weapon_ger_blitz', (x, y, z + 8), angles='0 90 0')
for x, y, z in ((-1800, 1500, LAB + 130), (-2500, 1450, LAB + 130), (-3100, 1560, LAB + 130), (-3750, 1740, LAB + 90), (-2090, 2200, LAB + 80)):
    m.entity('reflection_probe', (x, y, z))

# -- paths for the soldiers ------------------------------------------------------------------------
for name in ('station', 'rails_west', 'service'):
    r = next(r for r in m.rooms if r.name == name)
    walk(r.lo[:2], r.hi[:2], r.lo[2])
door_points()
cover_points(ACROSS + ALONG, LAB)

if __name__ == '__main__':
    finish('ger_nachtlicht', (START[0], START[1], LAB + 40))
