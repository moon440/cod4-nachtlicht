// SPDX-License-Identifier: GPL-3.0-or-later
// Mission 1: Fuehrerbunker, Berlin, 30 April 1945.
//
// The player is Feldwebel Anton Keller of Detachment Nachtlicht: signals
// engineers posted in the bunker, told they guard a radio plant. They hold the
// garden, lose it, and learn what the diesel under the stair really feeds.
//
// Each part can be started alone: +set start garden (lounge, power, lab, bell).

#include maps\_utility;
#include common_scripts\utility;
#include maps\_ger;

main()
{
	level._effect[ "ceiling_dust" ] = loadfx( "dust/dust_ceiling_ash_large" );
	level._effect[ "shell" ] = loadfx( "explosions/artilleryExp_dirt_brown" );
	level._effect[ "spark" ] = loadfx( "explosions/sparks_a" );
	level._effect[ "arc" ] = loadfx( "explosions/powerlines_a" );
	level._effect[ "bolt" ] = loadfx( "ger/bolt" );
	precacheItem( "ger_blitz" );
	precacheShader( "black" );
	precacheShader( "white" );
	precache_text();

	init_before_load();
	default_start( ::start_report );
	add_start( "garden", ::start_garden, &"GER_BUNKER_START_GARDEN" );
	add_start( "lounge", ::start_lounge, &"GER_BUNKER_START_LOUNGE" );
	add_start( "power", ::start_power, &"GER_BUNKER_START_POWER" );
	add_start( "lab", ::start_lab, &"GER_BUNKER_START_LAB" );
	add_start( "bell", ::start_bell, &"GER_BUNKER_START_BELL" );
	maps\_load::main();
	init_after_load();

	level.gate_garden = getent( "garden_gate", "targetname" );
	level.gate_vor = getent( "vor_gate", "targetname" );
	level.panel = getent( "secret_panel", "targetname" );
	level.squad = [];
	setExpFog( 900, 3200, 0.26, 0.19, 0.16, 0 );
	getent( "trig_generator", "targetname" ) trigger_off();
	getent( "trig_panel", "targetname" ) trigger_off();
	getent( "trig_bell", "targetname" ) trigger_off();
	thread shelling( "underground" );
	thread archive();
	thread blitzgewehr();		// there is one behind the wall
	thread hidden_file( 1, &"GER_BUNKER_L_FILE_1" );
	thread hidden_room( &"GER_BUNKER_L_ROOM" );
	radio_on( "radio_hidden", "ger_radio_hidden" );
	radio_on( "radio_garden", "ger_radio_koeniggraetzer" );
	radio_on( "radio_switchboard", "ger_radio_announcer" );
	radio_on( "radio_quarters", "ger_radio_sportpalast" );
}

// Every text a HUD element shows has to be known before the level starts.
precache_text()
{
	precacheString( &"GER_BUNKER_CHARGE" );
	precacheString( &"GER_BUNKER_INTRO_TITLE" );
	precacheString( &"GER_BUNKER_INTRO_PLACE" );
	precacheString( &"GER_BUNKER_INTRO_WHO" );
	precacheString( &"GER_BUNKER_LINDNER" );
	precacheString( &"GER_BUNKER_L_WAKE" );
	precacheString( &"GER_BUNKER_REUTER" );
	precacheString( &"GER_BUNKER_L_ORDERS_1" );
	precacheString( &"GER_BUNKER_L_ORDERS_2" );
	precacheString( &"GER_BUNKER_L_VAMPIR" );
	precacheString( &"GER_BUNKER_MATTHES" );
	precacheString( &"GER_BUNKER_L_MORE" );
	precacheString( &"GER_BUNKER_L_INSIDE" );
	precacheString( &"GER_BUNKER_L_MINISTRY" );
	precacheString( &"GER_BUNKER_L_SPEECH" );
	precacheString( &"GER_BUNKER_L_POWER" );
	precacheString( &"GER_BUNKER_L_GATE" );
	precacheString( &"GER_BUNKER_L_PANEL" );
	precacheString( &"GER_BUNKER_L_SECRET" );
	precacheString( &"GER_BUNKER_HALVARD" );
	precacheString( &"GER_BUNKER_L_LAB_1" );
	precacheString( &"GER_BUNKER_L_LAB_2" );
	precacheString( &"GER_BUNKER_L_LAB_3" );
	precacheString( &"GER_BUNKER_L_TUNNEL" );
	precacheString( &"GER_BUNKER_L_ENTER" );
	precacheString( &"GER_BUNKER_KELLER" );
	precacheString( &"GER_BUNKER_L_END_1" );
	precacheString( &"GER_BUNKER_L_END_2" );
	precacheString( &"GER_BUNKER_FILES" );
	precacheString( &"GER_BUNKER_L_FILES_1" );
	precacheString( &"GER_BUNKER_L_FILES_2" );
	precacheString( &"GER_BUNKER_L_FILES_3" );
	precacheString( &"GER_BUNKER_L_FILE_1" );
	precacheString( &"GER_BUNKER_L_ROOM" );
}

// -- where a test can begin ---------------------------------------------------
start_report()	{ thread play_from( 1 ); }
start_garden()	{ teleport_player( "obj_garden" );		thread play_from( 2 ); }
start_lounge()	{ teleport_player( "obj_inside" );		thread play_from( 3 ); }
start_power()	{ teleport_player( "squad_lounge" );	thread play_from( 4 ); }
start_lab()		{ teleport_player( "squad_lounge" );	thread play_from( 5 ); }
start_bell()	{ teleport_player( "obj_lab" );			thread play_from( 6 ); }

play_from( part )
{
	wait( 0.1 );		// the soldiers' scripts are ready one frame after _load
	level.officer = spawn_one( "officer" );
	level.officer thread magic_bullet_shield();
	level.squad = spawn_group( "squad" );
	for ( i = 0; i < level.squad.size; i++ )
		level.squad[ i ] thread magic_bullet_shield();		// they have names, and lines to the end

	if ( part <= 1 )
		report();
	if ( part <= 2 )
		garden();
	if ( part <= 3 )
		lounge();
	if ( part <= 4 )
		power();
	if ( part <= 5 )
		laboratory();
	bell();
}

// -- 1: the last quiet minutes --------------------------------------------------
report()
{
	lines = [];
	lines[ lines.size ] = &"GER_BUNKER_INTRO_TITLE";
	lines[ lines.size ] = &"GER_BUNKER_INTRO_PLACE";
	lines[ lines.size ] = &"GER_BUNKER_INTRO_WHO";
	thread maps\_introscreen::introscreen_feed_lines( lines );

	next_objective( &"GER_BUNKER_OBJ_REPORT", "obj_conference" );
	send_group( level.squad, "obj_conference", 200 );
	say( &"GER_BUNKER_LINDNER", &"GER_BUNKER_L_WAKE", 4 );

	trigger_wait_targetname( "trig_conference" );
	say( &"GER_BUNKER_REUTER", &"GER_BUNKER_L_ORDERS_1", 5 );
	say( &"GER_BUNKER_REUTER", &"GER_BUNKER_L_ORDERS_2", 5 );
	autosave_by_name( "report" );
}

// -- 2: the garden --------------------------------------------------------------
garden()
{
	next_objective( &"GER_BUNKER_OBJ_GARDEN", "obj_garden" );
	send_group( level.squad, "squad_garden", 260 );
	trigger_wait_targetname( "trig_garden" );
	thread garden_shells();
	say( &"GER_BUNKER_LINDNER", &"GER_BUNKER_L_VAMPIR", 5 );

	// They fight from their own cover and never make for the door itself: when they
	// did, the only safe place was indoors. A pause after each wave to reload.
	fight_wave( "garden_wave_1", "soviet_garden_far", 480, 1, 150 );
	autosave_by_name( "garden_1" );
	wait( 7 );
	fight_wave( "garden_wave_2", "soviet_garden_near", 420, 1, 150 );
	wait( 7 );
	thread say( &"GER_BUNKER_MATTHES", &"GER_BUNKER_L_MORE", 4 );
	autosave_by_name( "garden_2" );
	fight_wave( "garden_wave_3", "soviet_garden_near", 380, 2, 150 );

	next_objective( &"GER_BUNKER_OBJ_INSIDE", "obj_inside" );
	thread say( &"GER_BUNKER_REUTER", &"GER_BUNKER_L_INSIDE", 4 );
	send_group( level.squad, "squad_lounge", 220 );
	trigger_wait_targetname( "trig_back_inside" );
	bring_inside();
	level notify( "garden_left" );
	shut( level.gate_garden );

	leave_behind( 0 );
}

// A player who runs ahead must not lock his squad out: the gate waits for them,
// and whoever is still outside after that finds himself in the lounge.
bring_inside()
{
	late = squad_outside();
	for ( i = 0; i < 60 && late.size > 0; i++ )
	{
		wait( 0.2 );
		late = squad_outside();
	}
	spot = getent( "squad_lounge", "targetname" ).origin;
	for ( i = 0; i < late.size; i++ )
	{
		late[ i ] teleport( spot + ( 0, i * 40 - 40, 0 ), ( 0, 180, 0 ) );
		late[ i ] send_to( "squad_lounge", 220 );
	}
}

squad_outside()
{
	late = [];
	for ( i = 0; i < level.squad.size; i++ )
	{
		if ( isalive( level.squad[ i ] ) && level.squad[ i ].origin[ 0 ] < -620 )
			late[ late.size ] = level.squad[ i ];
	}
	return late;
}

garden_shells()
{
	level endon( "garden_left" );
	for ( ;; )
	{
		wait( randomfloatrange( 3, 8 ) );
		// Never nearer than the first breastworks: this is scenery, not a trap.
		spot = ( randomintrange( -2900, -1900 ), randomintrange( -850, 850 ), 260 );
		if ( distance( spot, level.player.origin ) < 500 )
			continue;
		playfx( level._effect[ "shell" ], spot );
		thread play_sound_in_space( "artillery_explosion", spot );
		earthquake( 0.25, 0.8, spot, 1600 );
	}
}

// -- 3: they come through the ministry ---------------------------------------------
lounge()
{
	next_objective( &"GER_BUNKER_OBJ_LOUNGE", "squad_lounge" );
	send_group( level.squad, "squad_lounge", 220 );
	squad_aim( 0.35 );
	say( &"GER_BUNKER_REUTER", &"GER_BUNKER_L_MINISTRY", 4 );
	fight_wave( "ministry_wave", "soviet_lounge_goal", 200, 2, 90 );
	fight_wave( "ministry_wave_2", "soviet_lounge_goal", 200, 1, 90 );
	autosave_by_name( "lounge" );
	say( &"GER_BUNKER_KELLER", &"GER_BUNKER_L_SPEECH", 6 );
}

// -- 4: the diesel ---------------------------------------------------------------------
power()
{
	lamps( "lights_cagelight_red_on" );
	radio_dead( "radio_switchboard" );
	radio_dead( "radio_quarters" );
	thread play_sound_in_space( "artillery_explosion", level.player.origin + ( 0, 0, 100 ) );
	earthquake( 0.5, 2, level.player.origin, 1000 );
	next_objective( &"GER_BUNKER_OBJ_POWER", "obj_generator" );
	thread power_lines();
	squad_aim( 0.35 );

	// Without power the upper gate cannot fall, and they come again in the dark.
	spawn_group( "blackout_wave", "soviet_lounge_goal", 260 );

	use = getent( "trig_generator", "targetname" );
	use trigger_on();
	use waittill( "trigger" );
	use trigger_off();
	playfx( level._effect[ "spark" ], getent( "obj_generator", "targetname" ).origin );
	lamps( "lights_cagelight_wht_on" );
	shut( level.gate_vor );
	wait( 0.5 );

	// The wall behind the engine was never a wall.
	level.panel playsound( "artillery_impact" );
	level.panel movez( -98, 4, 1, 1 );
	level.panel waittill( "movedone" );
	level.panel connectpaths();
	say( &"GER_BUNKER_MATTHES", &"GER_BUNKER_L_PANEL", 4 );
	say( &"GER_BUNKER_REUTER", &"GER_BUNKER_L_SECRET", 5 );
}

power_lines()
{
	say( &"GER_BUNKER_REUTER", &"GER_BUNKER_L_POWER", 5 );
	say( &"GER_BUNKER_REUTER", &"GER_BUNKER_L_GATE", 5 );
}

// -- 5: what the detachment was guarding ---------------------------------------------------
laboratory()
{
	if ( level.panel.origin[ 2 ] > -50 )		// a test started here
	{
		level.panel movez( -98, 0.1 );
		level.panel waittill( "movedone" );
		level.panel connectpaths();
	}
	next_objective( &"GER_BUNKER_OBJ_LAB", "obj_lab" );
	squad_aim( 1 );
	send_group( level.squad, "squad_lab", 300 );
	level.officer send_to( "squad_lab", 200 );
	level.doctor = spawn_one( "doctor" );
	level.doctor thread magic_bullet_shield();
	level.doctor send_to( "doctor_place", 32 );		// beside the panel, never before it
	spawn_group( "lab_guard" );

	trigger_wait_targetname( "trig_lab" );
	level notify( "underground" );
	leave_behind( 500 );
	autosave_by_name( "lab" );
	say( &"GER_BUNKER_HALVARD", &"GER_BUNKER_L_LAB_1", 5 );
	say( &"GER_BUNKER_HALVARD", &"GER_BUNKER_L_LAB_2", 6 );
	say( &"GER_BUNKER_REUTER", &"GER_BUNKER_L_LAB_3", 5 );
}

// -- 6: the Bell -------------------------------------------------------------------------------
bell()
{
	if ( !isdefined( level.doctor ) )
	{
		level.doctor = spawn_one( "doctor" );
		level.doctor thread magic_bullet_shield();
	}
	next_objective( &"GER_BUNKER_OBJ_PANEL", "obj_panel" );
	use = getent( "trig_panel", "targetname" );
	use trigger_on();
	use waittill( "trigger" );
	use trigger_off();

	next_objective( &"GER_BUNKER_OBJ_HOLD", "obj_bell" );
	thread say( &"GER_BUNKER_HALVARD", &"GER_BUNKER_L_TUNNEL", 5 );

	charge_bell( "tunnel_wave_", "soviet_lab_goal", &"GER_BUNKER_CHARGE" );

	next_objective( &"GER_BUNKER_OBJ_ENTER", "obj_bell" );
	thread say( &"GER_BUNKER_HALVARD", &"GER_BUNKER_L_ENTER", 6 );
	enter_bell();
	say( &"GER_BUNKER_KELLER", &"GER_BUNKER_L_END_1", 5 );
	say( &"GER_BUNKER_KELLER", &"GER_BUNKER_L_END_2", 6 );
	mission_over( "ger_eule" );
}

// -- the archive: not an objective, only for those who look ---------------------------------------
archive()
{
	getent( "trig_archive", "targetname" ) waittill( "trigger" );
	getent( "trig_archive", "targetname" ) trigger_off();
	say( &"GER_BUNKER_FILES", &"GER_BUNKER_L_FILES_1", 7 );
	say( &"GER_BUNKER_FILES", &"GER_BUNKER_L_FILES_2", 7 );
	say( &"GER_BUNKER_KELLER", &"GER_BUNKER_L_FILES_3", 5 );
}
