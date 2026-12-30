// SPDX-License-Identifier: GPL-3.0-or-later
// Mission 6: Berlin, 30 April 1945, one hour earlier. The Bell gives them back to the
// laboratory while they themselves still hold the garden upstairs. The Soviets' own
// machine has to go, somebody has to be the blackout of mission 1, and at the end the
// player decides whether the circle closes: he lies down beside the Bell in 1938 and is
// the frozen man of mission 2, or he breaks it.

#include maps\_utility;
#include common_scripts\utility;
#include maps\_ger;
#include maps\_ger_sneak;

main()
{
	level._effect[ "bolt" ] = loadfx( "ger/bolt" );
	level._effect[ "arc" ] = loadfx( "explosions/powerlines_a" );
	level._effect[ "spark" ] = loadfx( "explosions/sparks_a" );
	level._effect[ "ceiling_dust" ] = loadfx( "dust/dust_ceiling_ash_large" );
	level._effect[ "blast" ] = loadfx( "explosions/artilleryExp_dirt_brown" );
	precacheShader( "black" );
	precacheShader( "white" );
	precacheItem( "ger_blitz" );
	precache_text();

	init_before_load();
	sneak_precache();
	default_start( ::start_arrival );
	add_start( "station", ::start_station, &"GER_NACHTLICHT_START_STATION" );
	add_start( "wall", ::start_wall, &"GER_NACHTLICHT_START_WALL" );
	add_start( "choice", ::start_choice, &"GER_NACHTLICHT_START_CHOICE" );
	maps\_load::main();
	init_after_load();
	sneak_anims();

	level.squad = [];
	level.panel = getent( "secret_panel", "targetname" );
	level.rock = getent( "cave_in", "targetname" );
	level.rock hide();
	level.rock notSolid();
	level.rock connectPaths();
	for ( i = 1; i <= 3; i++ )
	{
		getent( "trig_charge_" + i, "targetname" ) trigger_off();
		getent( "charge_box_" + i, "targetname" ) hide();
	}
	getent( "trig_wall", "targetname" ) trigger_off();
	getent( "trig_battery", "targetname" ) trigger_off();
	getent( "trig_engine", "targetname" ) trigger_off();
	getent( "trig_break", "targetname" ) trigger_off();
	getent( "trig_bell", "targetname" ) trigger_off();
	setExpFog( 900, 4200, 0.2, 0.2, 0.22, 0 );
	level.player takeWeapon( "beretta" );
	level.player giveWeapon( "ger_blitz" );
	thread time_slip( 5 );
	thread blitzgewehr();
	thread shelling( "campaign_over" );		// the same shells as in mission 1
	thread hidden_file( 1, &"GER_NACHTLICHT_L_FILE_1" );
	thread hidden_file( 2, &"GER_NACHTLICHT_L_FILE_2" );
	thread hidden_room( &"GER_NACHTLICHT_L_ROOM" );
}

// Every text a HUD element shows has to be known before the level starts.
precache_text()
{
	precacheString( &"GER_NACHTLICHT_INTRO_TITLE" );
	precacheString( &"GER_NACHTLICHT_INTRO_PLACE" );
	precacheString( &"GER_NACHTLICHT_INTRO_WHO" );
	precacheString( &"GER_NACHTLICHT_FUSE" );
	precacheString( &"GER_NACHTLICHT_COMING" );
	precacheString( &"GER_NACHTLICHT_REUTER" );
	precacheString( &"GER_NACHTLICHT_BEHIND" );
	precacheString( &"GER_NACHTLICHT_LINDNER" );
	precacheString( &"GER_NACHTLICHT_MATTHES" );
	precacheString( &"GER_NACHTLICHT_VOGT" );
	precacheString( &"GER_NACHTLICHT_HALVARD" );
	precacheString( &"GER_NACHTLICHT_BERLIN" );
	precacheString( &"GER_NACHTLICHT_L_ARRIVE_1" );
	precacheString( &"GER_NACHTLICHT_L_ARRIVE_2" );
	precacheString( &"GER_NACHTLICHT_L_ARRIVE_3" );
	precacheString( &"GER_NACHTLICHT_L_TUNNEL" );
	precacheString( &"GER_NACHTLICHT_L_BATTERY" );
	precacheString( &"GER_NACHTLICHT_L_SELF" );
	precacheString( &"GER_NACHTLICHT_L_STATION_1" );
	precacheString( &"GER_NACHTLICHT_L_STATION_2" );
	precacheString( &"GER_NACHTLICHT_L_STATION_3" );
	precacheString( &"GER_NACHTLICHT_L_PLANT_1" );
	precacheString( &"GER_NACHTLICHT_L_PLANT_2" );
	precacheString( &"GER_NACHTLICHT_L_RUN" );
	precacheString( &"GER_NACHTLICHT_L_BLOWN" );
	precacheString( &"GER_NACHTLICHT_L_ALONE_1" );
	precacheString( &"GER_NACHTLICHT_L_ALONE_2" );
	precacheString( &"GER_NACHTLICHT_L_WALL" );
	precacheString( &"GER_NACHTLICHT_L_DOOR_1" );
	precacheString( &"GER_NACHTLICHT_L_DOOR_2" );
	precacheString( &"GER_NACHTLICHT_L_DOOR_3" );
	precacheString( &"GER_NACHTLICHT_L_SHUT" );
	precacheString( &"GER_NACHTLICHT_L_CHOICE_1" );
	precacheString( &"GER_NACHTLICHT_L_CHOICE_2" );
	precacheString( &"GER_NACHTLICHT_L_CHOICE_3" );
	precacheString( &"GER_NACHTLICHT_L_BELL_1" );
	precacheString( &"GER_NACHTLICHT_L_BELL_2" );
	precacheString( &"GER_NACHTLICHT_L_BELL_3" );
	precacheString( &"GER_NACHTLICHT_L_BREAK_1" );
	precacheString( &"GER_NACHTLICHT_L_BREAK_2" );
	precacheString( &"GER_NACHTLICHT_L_BREAK_3" );
	precacheString( &"GER_NACHTLICHT_L_BERLIN" );
	precacheString( &"GER_NACHTLICHT_L_FILE_1" );
	precacheString( &"GER_NACHTLICHT_L_FILE_2" );
	precacheString( &"GER_NACHTLICHT_L_ROOM" );
}

start_arrival()	{ play_from( 1 ); }
start_station()	{ teleport_player( "obj_back" );	play_from( 2 ); }
start_wall()	{ teleport_player( "squad_lab" );	play_from( 3 ); }
start_choice()	{ teleport_player( "squad_lab" );	play_from( 4 ); }

play_from( part )
{
	wait( 0.1 );		// the soldiers' scripts are ready one frame after _load
	level.officer = spawn_one( "officer" );
	level.officer thread magic_bullet_shield();
	level.squad = spawn_group( "squad" );
	for ( i = 0; i < level.squad.size; i++ )
		level.squad[ i ] thread magic_bullet_shield();		// they have names, and lines to the end
	level.doctor = spawn_one( "doctor" );
	level.doctor thread magic_bullet_shield();
	level.doctor send_to( "doctor_place", 32 );
	squad_aim( 0.35 );

	if ( part <= 1 )
		arrival();
	if ( part <= 2 )
		station();
	if ( part <= 3 )
		behind_the_wall();
	choice();
}

// -- 1: an hour early -----------------------------------------------------------------------
arrival()
{
	fade( "white", 0.05, 1 );
	lines = [];
	lines[ lines.size ] = &"GER_NACHTLICHT_INTRO_TITLE";
	lines[ lines.size ] = &"GER_NACHTLICHT_INTRO_PLACE";
	lines[ lines.size ] = &"GER_NACHTLICHT_INTRO_WHO";
	thread maps\_introscreen::introscreen_feed_lines( lines );
	thread fade( "white", 4, 0 );

	say( &"GER_NACHTLICHT_HALVARD", &"GER_NACHTLICHT_L_ARRIVE_1", 5 );
	say( &"GER_NACHTLICHT_REUTER", &"GER_NACHTLICHT_L_ARRIVE_2", 5 );
	say( &"GER_NACHTLICHT_HALVARD", &"GER_NACHTLICHT_L_ARRIVE_3", 6 );
}

// -- 2: the other machine --------------------------------------------------------------------
station()
{
	next_objective( &"GER_NACHTLICHT_OBJ_STATION", "obj_station" );
	thread say( &"GER_NACHTLICHT_REUTER", &"GER_NACHTLICHT_L_STATION_1", 5 );
	everyone_to( "squad_station", 260 );
	thread their_machine();
	trigger_wait_targetname( "trig_tunnel" );
	thread say( &"GER_NACHTLICHT_MATTHES", &"GER_NACHTLICHT_L_TUNNEL", 4 );
	spawn_group( "lab_wave_1", "soviet_tunnel", 300 );
	spawn_group( "station_guard", "soviet_station", 480 );
	trigger_wait_targetname( "trig_station" );
	autosave_by_name( "station" );
	thread say( &"GER_NACHTLICHT_LINDNER", &"GER_NACHTLICHT_L_STATION_2", 5 );

	raid();

	// Back through the tunnel with the last of them behind him.
	next_objective( &"GER_NACHTLICHT_OBJ_BACK", "obj_back" );
	thread say( &"GER_NACHTLICHT_REUTER", &"GER_NACHTLICHT_L_RUN", 5 );
	spawn_group( "station_wave_3", "soviet_station", 480 );
	everyone_to( "squad_lab", 280 );
	thread time_left( 40, &"GER_NACHTLICHT_FUSE", "their_end", "@GER_NACHTLICHT_BURIED" );
	trigger_wait_targetname( "trig_back" );
	level notify( "their_end" );
	bury_station();
	say( &"GER_NACHTLICHT_HALVARD", &"GER_NACHTLICHT_L_BLOWN", 6 );
	autosave_by_name( "buried" );
}

their_machine()
{
	level endon( "their_end" );
	rings = getentarray( "their_ring", "targetname" );
	top = getentarray( "their_bell", "targetname" )[ 0 ].origin;
	for ( ;; )
	{
		for ( i = 0; i < rings.size; i++ )
			rings[ i ] rotateyaw( 120 - 240 * ( i % 2 ), 1 );
		if ( randomint( 3 ) == 0 )
			playfx( level._effect[ "arc" ], top + ( 0, 0, 150 ) );
		wait( 1 );
	}
}

// Three charges, in whatever order he likes. Until the last one is set their machine brings
// three more men every quarter of a minute: hurrying wins this, waiting does not.
raid()
{
	next_objective( &"GER_NACHTLICHT_OBJ_CHARGES", "obj_charge_1" );
	level.planted = 0;
	for ( i = 1; i <= 3; i++ )
	{
		objective_additionalposition( level.objective_number, i - 1, getent( "obj_charge_" + i, "targetname" ).origin );
		thread plant( i, level.objective_number );
	}
	everyone_to( "squad_station_2", 340 );
	thread say( &"GER_NACHTLICHT_REUTER", &"GER_NACHTLICHT_L_STATION_3", 6 );
	thread arrivals();
	while ( level.planted < 2 )
		wait( 0.1 );
	autosave_by_name( "charge_2" );
	thread say( &"GER_NACHTLICHT_VOGT", &"GER_NACHTLICHT_L_PLANT_1", 4 );
	spawn_group( "station_wave_1", "soviet_station", 480 );
	while ( level.planted < 3 )
		wait( 0.1 );
	level notify( "all_planted" );
}

plant( number, task )
{
	use = getent( "trig_charge_" + number, "targetname" );
	use trigger_on();
	use waittill( "trigger" );
	use trigger_off();
	getent( "charge_box_" + number, "targetname" ) show();
	level.player playLocalSound( "ger_radio_click" );
	objective_additionalposition( task, number - 1, ( 0, 0, 0 ) );
	level.planted++;
}

arrivals()
{
	level endon( "all_planted" );
	pad = getentarray( "their_bell", "targetname" )[ 0 ].origin;
	first = true;
	for ( ;; )
	{
		wait( 15 );
		if ( getaiarray( "axis" ).size > 9 )
			continue;
		playfx( level._effect[ "arc" ], pad + ( 0, 0, 150 ) );
		playfx( level._effect[ "bolt" ], pad + ( 110, 0, 60 ) );
		thread play_sound_in_space( "ger_blitz_hit", pad );
		earthquake( 0.3, 1, pad, 1400 );
		wait( 0.4 );
		spawn_group( "arrivals", "soviet_station", 480 );
		if ( first )
			thread say( &"GER_NACHTLICHT_MATTHES", &"GER_NACHTLICHT_L_PLANT_2", 4 );
		first = false;
	}
}

bury_station()
{
	mouth = getent( "tunnel_mouth", "targetname" ).origin;
	leave_behind( 500 );
	thread play_sound_in_space( "artillery_explosion", mouth );
	earthquake( 0.8, 3, level.player.origin, 3000 );
	playfx( level._effect[ "blast" ], mouth );
	level.rock show();
	level.rock solid();
	level.rock disconnectPaths();
	late = level.squad;
	late[ late.size ] = level.officer;
	spot = getent( "squad_lab", "targetname" ).origin;
	for ( i = 0; i < late.size; i++ )
	{
		if ( late[ i ].origin[ 0 ] < -480 )
			late[ i ] teleport( spot + ( i * 50 - 75, 120, 0 ), ( 0, 180, 0 ) );
	}
}

// -- 3: who put the light out --------------------------------------------------------------------
// Everything heard through the door is what Keller heard in mission 1, on the other side.
behind_the_wall()
{
	wireless = getent( "radio_switchboard", "targetname" );
	wireless playLoopSound( "ger_radio_announcer" );
	next_objective( &"GER_NACHTLICHT_OBJ_WALL", "obj_wall" );
	use = getent( "trig_wall", "targetname" );
	use trigger_on();
	thread alone_lines();
	use waittill( "trigger" );
	use trigger_off();
	autosave_by_name( "past_self" );		// seen, he tries again from here
	sneak_begin();
	thread met_himself();
	guards( "past_self" );
	level.panel playsound( "artillery_impact" );
	level.panel movez( -98, 3, 0.8, 0.8 );
	thread wall_lines();

	next_objective( &"GER_NACHTLICHT_OBJ_BATTERY", "obj_battery" );
	use = getent( "trig_battery", "targetname" );
	use trigger_on();
	use waittill( "trigger" );
	use trigger_off();
	playfx( level._effect[ "spark" ], getent( "obj_battery", "targetname" ).origin );
	wireless stopLoopSound();
	level.player playLocalSound( "ger_radio_click" );
	thread say( &"GER_KELLER", &"GER_NACHTLICHT_L_SELF", 5 );

	next_objective( &"GER_NACHTLICHT_OBJ_ENGINE", "obj_engine" );
	use = getent( "trig_engine", "targetname" );
	use trigger_on();
	use waittill( "trigger" );
	use trigger_off();
	sneak_end();		// from here on the clock is the danger
	playfx( level._effect[ "spark" ], getent( "obj_engine", "targetname" ).origin );
	lamps( "lights_cagelight_red_on" );
	level.player playLocalSound( "ger_radio_click" );
	thread door_lines();

	next_objective( &"GER_NACHTLICHT_OBJ_BEHIND", "obj_behind" );
	thread time_left( 20, &"GER_NACHTLICHT_COMING", "wall_shut", "@GER_NACHTLICHT_MET" );
	trigger_wait_targetname( "trig_behind" );
	level notify( "wall_shut" );
	level.panel playsound( "artillery_impact" );
	level.panel movez( 98, 1.5, 0.3, 0.3 );
	level.panel waittill( "movedone" );
	for ( i = 0; i < level.guards.size; i++ )
	{
		if ( isdefined( level.guards[ i ] ) )
			level.guards[ i ] delete();
	}
	say( &"GER_KELLER", &"GER_NACHTLICHT_L_SHUT", 5 );
	autosave_by_name( "wall" );
}

alone_lines()
{
	say( &"GER_NACHTLICHT_REUTER", &"GER_NACHTLICHT_L_ALONE_1", 5 );
	say( &"GER_NACHTLICHT_HALVARD", &"GER_NACHTLICHT_L_ALONE_2", 6 );
	say( &"GER_KELLER", &"GER_NACHTLICHT_L_WALL", 5 );
}

// Whoever of them turns round and is sure of what he sees ends the story there.
met_himself()
{
	level endon( "sneak_over" );
	level waittill( "alarm" );
	thread fade( "white", 0.4, 1 );
	setDvar( "ui_deadquote", "@GER_NACHTLICHT_SEEN" );
	level.player disableWeapons();
	missionFailedWrapper();
}

wall_lines()
{
	say( &"GER_NACHTLICHT_BEHIND", &"GER_NACHTLICHT_L_DOOR_1", 5 );
	say( &"GER_KELLER", &"GER_NACHTLICHT_L_BATTERY", 6 );
}

door_lines()
{
	wait( 1.5 );
	say( &"GER_NACHTLICHT_BEHIND", &"GER_NACHTLICHT_L_DOOR_2", 5 );
	say( &"GER_KELLER", &"GER_NACHTLICHT_L_DOOR_3", 4 );
}

// -- 4: the player decides ---------------------------------------------------------------------------
choice()
{
	next_objective( &"GER_NACHTLICHT_OBJ_DOWN", "obj_down" );
	trigger_wait_targetname( "trig_choice" );
	level.charge = 70;
	thread bell_turns();
	say( &"GER_NACHTLICHT_HALVARD", &"GER_NACHTLICHT_L_CHOICE_1", 7 );
	say( &"GER_NACHTLICHT_REUTER", &"GER_NACHTLICHT_L_CHOICE_2", 7 );
	thread say( &"GER_KELLER", &"GER_NACHTLICHT_L_CHOICE_3", 6 );
	next_objective( &"GER_NACHTLICHT_OBJ_CHOICE", "obj_bell" );
	thread choose( "trig_bell", "bell" );
	thread choose( "trig_break", "break" );
	level waittill( "chosen", what );
	level.no_slip = true;
	level notify( "campaign_over" );
	objectives_done();
	if ( what == "bell" )
	{
		into_the_bell();
		say( &"GER_KELLER", &"GER_NACHTLICHT_L_BELL_1", 6 );
		say( &"GER_KELLER", &"GER_NACHTLICHT_L_BELL_2", 7 );
		say( &"GER_KELLER", &"GER_NACHTLICHT_L_BELL_3", 7 );
	}
	else
	{
		break_the_bell();
		say( &"GER_KELLER", &"GER_NACHTLICHT_L_BREAK_1", 6 );
		say( &"GER_KELLER", &"GER_NACHTLICHT_L_BREAK_2", 7 );
		say( &"GER_KELLER", &"GER_NACHTLICHT_L_BREAK_3", 7 );
	}
	say( &"GER_NACHTLICHT_BERLIN", &"GER_NACHTLICHT_L_BERLIN", 8 );
	mission_over();
}

choose( name, what )
{
	level endon( "chosen" );
	use = getent( name, "targetname" );
	use trigger_on();
	use waittill( "trigger" );
	level notify( "chosen", what );
}

break_the_bell()
{
	level.player enableInvulnerability();
	level.player freezeControls( true );
	coils = getentarray( "coil", "targetname" );
	for ( i = 0; i < coils.size; i++ )
	{
		playfx( level._effect[ "arc" ], coils[ i ].origin + ( 0, 0, 100 ) );
		thread play_sound_in_space( "ger_blitz_fire", coils[ i ].origin );
		wait( 0.4 );
	}
	thread play_sound_in_space( "artillery_explosion", level.player.origin );
	earthquake( 0.9, 4, level.player.origin, 2000 );
	fade( "white", 1, 1 );
	fade( "black", 3, 1 );
}
