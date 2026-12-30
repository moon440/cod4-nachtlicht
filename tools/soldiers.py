# SPDX-License-Identifier: GPL-3.0-or-later
"""soldiers.py - writes CoD4's soldier scripts for the converted uniforms.

    python tools/soldiers.py

A CHARACTER is a look: body, head, headgear, webbing. An AITYPE is a role:
team, weapon, health, and which looks it picks from. A map places an aitype
with the class name actor_<aitype>.

CoD4's single player ties the player to the team called "allies", so that is
the script name of the German side here; the Soviets are "axis". The player
never sees either word.
"""
import os

RAW = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src', 'raw'))

GER, RUS = 'char_ger_wermacht_', 'char_rus_guard_'
# name: (voice, body, attached models)
CHARACTERS = {
    'ger_grenadier_a': ('russian', GER + 'body1_1', ['char_ger_waffen_head1_1', GER + 'helm1', GER + 'gear1']),
    'ger_grenadier_b': ('russian', GER + 'body1_2', ['char_ger_waffen_head2_2', GER + 'helm1', GER + 'gear2']),
    'ger_grenadier_c': ('russian', GER + 'body1_1', ['char_ger_waffen_head3_3', GER + 'helm_wire1', GER + 'gear3']),
    'ger_technician': ('russian', GER + 'body1_2', ['char_ger_waffen_head4_4', GER + 'softcap1', GER + 'gear4']),
    'ger_officer': ('russian', GER + 'body1_1', ['char_ger_waffen_head2_5', GER + 'officercap1']),
    'rus_guard_a': ('russian', RUS + 'body1_1', [RUS + 'head1_1', RUS + 'helm1', RUS + 'body1_gear1_1']),
    'rus_guard_b': ('russian', RUS + 'body1_2', [RUS + 'head2_2', RUS + 'ushankaup1', RUS + 'body1_gear2_1']),
    'rus_guard_c': ('russian', RUS + 'body1_1', [RUS + 'head3_3', RUS + 'helm1', RUS + 'body1_gear3_1']),
    'rus_commissar': ('russian', RUS + 'commissar', []),       # has head and cap already; a second head stops the game (128 bones)
    'rus_guard_d': ('russian', RUS + 'body1_2', [RUS + 'head4_4', RUS + 'ushankadown1', RUS + 'body1_gear1_1']),
}
GRENADIERS = ['ger_grenadier_a', 'ger_grenadier_b', 'ger_grenadier_c']
GUARDS = ['rus_guard_a', 'rus_guard_b', 'rus_guard_c', 'rus_guard_d']
# name: (team, weapon, sidearm, health, accuracy, engage near, engage far, looks)
# The Soviet weapons are CoD4's until the PPSh and Mosin are converted; the
# AK's and the Dragunov's descent makes them the least jarring stand-ins.
AITYPES = {
    'ally_ger_rifle': ('allies', 'mp44', 'beretta', 150, 0.2, (256, 0), (768, 1024), GRENADIERS),
    'ally_ger_technician': ('allies', 'mp44', 'beretta', 150, 0.1, (256, 0), (512, 768), ['ger_technician']),
    'ally_ger_officer': ('allies', 'mp44', 'beretta', 300, 0.2, (256, 0), (768, 1024), ['ger_officer']),
    'enemy_rus_assault': ('axis', 'ak47', 'beretta', 150, 0.2, (128, 0), (640, 900), GUARDS),
    'enemy_rus_commissar': ('axis', 'ak47', 'beretta', 250, 0.3, (256, 0), (640, 900), ['rus_commissar']),     # commissar() in _ger.gsc
    'enemy_rus_marksman': ('axis', 'dragunov', 'beretta', 100, 0.3, (512, 256), (1500, 2500), GUARDS[1:3]),
}


def write(path, text):
    path = os.path.join(RAW, path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', newline='\n') as f:
        f.write(text)


def character(name, voice, body, parts):
    put = ''.join(f'\tself attach( "{p}", "", true );\n' for p in parts)
    load = ''.join(f'\tprecacheModel( "{p}" );\n' for p in [body] + parts)
    write(f'character/{name}.gsc', f'''// Made by tools/soldiers.py: change it there.
main()
{{
\tself setModel( "{body}" );
{put}\tself.voice = "{voice}";
}}

precache()
{{
{load}}}
''')
    # The linker reads this list, not the script.
    write(f'character/{name}.csv', f'rawfile,character/{name}.gsc\n' + ''.join(f'xmodel,{p}\n' for p in [body] + parts))


def aitype(name, team, weapon, side, health, accuracy, near, far, looks):
    cases = ''.join(f'\tcase {i}:\n\t\tcharacter\\{c}::main();\n\t\tbreak;\n' for i, c in enumerate(looks))
    load = ''.join(f'\tcharacter\\{c}::precache();\n' for c in looks)
    write(f'aitype/{name}.gsc', f'''// Made by tools/soldiers.py: change it there.
/*QUAKED actor_{name} ({'0.0 0.25 1.0' if team == 'allies' else '1.0 0.25 0.0'}) (-16 -16 0) (16 16 72) SPAWNER FORCESPAWN UNDELETABLE ENEMYINFO
defaultmdl="{CHARACTERS[looks[0]][1]}"
*/
main()
{{
\tself.animTree = "";
\tself.team = "{team}";
\tself.type = "human";
\tself.accuracy = {accuracy};
\tself.health = {health};
\tself.weapon = "{weapon}";
\tself.secondaryweapon = "{side}";
\tself.sidearm = "{side}";
\tself.grenadeWeapon = "fraggrenade";
\tself.grenadeAmmo = {0 if team == 'allies' else 1};

\tself setEngagementMinDist( {near[0]:.6f}, {near[1]:.6f} );
\tself setEngagementMaxDist( {far[0]:.6f}, {far[1]:.6f} );

\tswitch( codescripts\\character::get_random_character( {len(looks)} ) )
\t{{
{cases}\t}}
}}

spawner()
{{
\tself setspawnerteam( "{team}" );
}}

precache()
{{
{load}
\tprecacheItem( "{weapon}" );
\tprecacheItem( "{side}" );
\tprecacheItem( "fraggrenade" );
}}
''')
    write(f'aitype/{name}.csv', f'rawfile,aitype/{name}.gsc\n'
          + ''.join(f'character,{c}\n' for c in looks)
          + ''.join(f'weapon,sp/{w}\n' for w in (weapon, side, 'fraggrenade')))


if __name__ == '__main__':
    for n, (voice, body, parts) in CHARACTERS.items():
        character(n, voice, body, parts)
    for n, row in AITYPES.items():
        aitype(n, *row)
    print(f'{len(CHARACTERS)} looks, {len(AITYPES)} soldier types')
