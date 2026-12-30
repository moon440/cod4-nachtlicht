// SPDX-License-Identifier: GPL-3.0-or-later
// Mission 3: Works Nordlicht, August 1944. The place is invented.
//
// The Bell sets the squad down among the rockets, and the Soviets come through the
// rock after them. The Blitzgewehr, a gun on the rails, the storeroom, the
// gate of the night shift, and a rocket that has to fly before anyone gets out.
//
// Each part can be started alone: +set start hall (rockets, launch, escape).

#include maps\_utility;
#include common_scripts\utility;
#include maps\_ger;

main()
{
	level._effect[ "bolt" ] = loadfx( "ger/bolt" );
	level._effect[ "arc" ] = loadfx( "explosions/powerlines_a" );
	level._effect[ "steam" ] = loadfx( "smoke/launchtube_steam" );
	level._effect[ "flame" ] = loadfx( "fire/jet_afterburner" );
	level._effect[ "trail" ] = loadfx( "smoke/smoke_geotrail_icbm" );
	level._effect[ "big_blast" ] = loadfx( "explosions/large_vehicle_explosion" );
	level._effect[ "burn" ] = loadfx( "fire/firelp_large_pm" );
	precacheShellShock( "default" );
	precacheShader( "black" );
	precacheShader( "white" );
	precacheItem( "ger_blitz" );
	precache_text();

	init_before_load();
	default_start( ::start_arrival );
	add_start( "hall", ::start_hall, &"GER_NORDLICHT_START_HALL" );
	add_start( "rockets", ::start_rockets, &"GER_NORDLICHT_START_ROCKETS" );
	add_start( "launch", ::start_launch, &"GER_NORDLICHT_START_LAUNCH" );
	add_start( "escape", ::start_escape, &"GER_NORDLICHT_START_ESCAPE" );
	maps\_load::main();
	init_after_load();

	level.squad = [];
	setExpFog( 900, 5200, 0.1, 0.12, 0.16, 0 );
	getent( "trig_shift", "targetname" ) trigger_off();
	getent( "trig_console", "targetname" ) trigger_off();
	getent( "escape_gate", "targetname" ) disconnectpaths();
	getent( "trig_wagon", "targetname" ) trigger_off();
	for ( i = 1; i <= 5; i++ )
		getent( "trig_valve_" + i, "targetname" ) trigger_off();
	getent( "wagon", "targetname" ) connectpaths();
	rubble = getent( "rubble", "targetname" );
	rubble connectpaths();
	rubble hide();
	rubble notSolid();
	thread time_slip( 5 );
	thread blitzgewehr();
	thread blitz_on_the_table();
	radio_on( "radio_office", "ger_radio_koeniggraetzer" );
	thread hidden_file( 1, &"GER_NORDLICHT_L_FILE_1" );
	thread hidden_file( 2, &"GER_NORDLICHT_L_FILE_2" );
	thread hidden_file( 3, &"GER_NORDLICHT_L_FILE_3" );
	thread hidden_room( &"GER_NORDLICHT_L_ROOM" );
}

// Every text a HUD element shows has to be known before the level starts.
precache_text()
{
	precacheString( &"GER_NORDLICHT_INTRO_TITLE" );
	precacheString( &"GER_NORDLICHT_INTRO_PLACE" );
	precacheString( &"GER_NORDLICHT_INTRO_WHO" );
	precacheString( &"GER_NORDLICHT_TANKS" );
	precacheString( &"GER_NORDLICHT_IGNITION" );
	precacheString( &"GER_NORDLICHT_REUTER" );
	precacheString( &"GER_NORDLICHT_LINDNER" );
	precacheString( &"GER_NORDLICHT_MATTHES" );
	precacheString( &"GER_NORDLICHT_VOGT" );
	precacheString( &"GER_NORDLICHT_HALVARD" );
	precacheString( &"GER_NORDLICHT_L_ARRIVE_1" );
	precacheString( &"GER_NORDLICHT_L_ARRIVE_2" );
	precacheString( &"GER_NORDLICHT_L_BLITZ" );
	precacheString( &"GER_NORDLICHT_L_HALL_1" );
	precacheString( &"GER_NORDLICHT_L_HALL_2" );
	precacheString( &"GER_NORDLICHT_L_HALL_3" );
	precacheString( &"GER_NORDLICHT_L_HALL_4" );
	precacheString( &"GER_NORDLICHT_L_BARRICADE" );
	precacheString( &"GER_NORDLICHT_L_BRAKE" );
	precacheString( &"GER_NORDLICHT_L_STORES_1" );
	precacheString( &"GER_NORDLICHT_L_STORES_2" );
	precacheString( &"GER_NORDLICHT_L_SHIFT_1" );
	precacheString( &"GER_NORDLICHT_L_SHIFT_2" );
	precacheString( &"GER_NORDLICHT_L_SHIFT_3" );
	precacheString( &"GER_NORDLICHT_L_B_1" );
	precacheString( &"GER_NORDLICHT_L_LAUNCH_1" );
	precacheString( &"GER_NORDLICHT_L_LAUNCH_2" );
	precacheString( &"GER_NORDLICHT_L_LAUNCH_3" );
	precacheString( &"GER_NORDLICHT_L_LAUNCH_4" );
	precacheString( &"GER_NORDLICHT_L_LAUNCH_5" );
	precacheString( &"GER_NORDLICHT_L_VALVE_1" );
	precacheString( &"GER_NORDLICHT_L_VALVE_2" );
	precacheString( &"GER_NORDLICHT_L_VALVE_3" );
	precacheString( &"GER_NORDLICHT_L_VALVE_4" );
	precacheString( &"GER_NORDLICHT_L_VALVE_5" );
	precacheString( &"GER_NORDLICHT_L_RUN" );
	precacheString( &"GER_NORDLICHT_L_OUT_1" );
	precacheString( &"GER_NORDLICHT_L_OUT_2" );
	precacheString( &"GER_NORDLICHT_L_END_1" );
	precacheString( &"GER_NORDLICHT_L_END_2" );
	precacheString( &"GER_NORDLICHT_L_FILE_1" );
	precacheString( &"GER_NORDLICHT_L_FILE_2" );
	precacheString( &"GER_NORDLICHT_L_FILE_3" );
	precacheString( &"GER_NORDLICHT_L_ROOM" );
}

start_arrival()	{ play_from( 1 ); }
start_hall()	{ teleport_player( "squad_arrival" );	play_from( 2 ); }
start_rockets()	{ teleport_player( "squad_stores" );		play_from( 3 ); }
start_launch()	{ teleport_player( "obj_launch" );		play_from( 4 ); }
start_escape()	{ teleport_player( "obj_hold" );		play_from( 5 ); }

play_from( part )
{
	wait( 0.1 );		// the soldiers' scripts are ready one frame after _load
	level.officer = spawn_one( "officer" );
	level.officer thread magic_bullet_shield();
	level.squad = spawn_group( "squad" );
	for ( i = 0; i < level.squad.size; i++ )
		level.squad[ i ] thread magic_bullet_shield();		// they have names, and lines to the end
	squad_aim( 0.35 );

	if ( part > 1 )
		take_blitz();
	if ( part <= 1 )
		arrival();
	if ( part <= 2 )
		hall_a();
	if ( part <= 3 )
		hall_b();
	if ( part <= 4 )
		launch();
	escape();
}

// -- 1: under the mountain -----------------------------------------------------------
arrival()
{
	fade( "white", 0.05, 1 );
	lines = [];
	lines[ lines.size ] = &"GER_NORDLICHT_INTRO_TITLE";
	lines[ lines.size ] = &"GER_NORDLICHT_INTRO_PLACE";
	lines[ lines.size ] = &"GER_NORDLICHT_INTRO_WHO";
	thread maps\_introscreen::introscreen_feed_lines( lines );
	thread fade( "white", 4, 0 );

	next_objective( &"GER_NORDLICHT_OBJ_BLITZ", "obj_blitz" );
	say( &"GER_NORDLICHT_REUTER", &"GER_NORDLICHT_L_ARRIVE_1", 5 );
	everyone_to( "squad_arrival", 200 );
	thread say( &"GER_NORDLICHT_MATTHES", &"GER_NORDLICHT_L_ARRIVE_2", 5 );
	while ( !isdefined( level.has_blitz ) )
		wait( 0.1 );
	say( &"GER_KELLER", &"GER_NORDLICHT_L_BLITZ", 6 );
	autosave_by_name( "blitz" );
}

blitz_on_the_table()
{
	getent( "trig_blitz", "targetname" ) waittill( "trigger" );
	take_blitz();
}

// It takes the pistol's place, so that the rifle stays at hand.
take_blitz()
{
	if ( isdefined( level.has_blitz ) )
		return;
	level.has_blitz = true;
	getent( "trig_blitz", "targetname" ) trigger_off();
	getent( "blitz", "targetname" ) delete();
	level.player takeWeapon( "beretta" );
	level.player giveWeapon( "ger_blitz" );
	level.player switchToWeapon( "ger_blitz" );
}

// -- 2: hall A, the ride ----------------------------------------------------------------
hall_a()
{
	next_objective( &"GER_NORDLICHT_OBJ_HALL", "obj_hall" );
	trigger_wait_targetname( "trig_hall" );
	everyone_to( "squad_hall", 140 );
	next_objective( &"GER_NORDLICHT_OBJ_WAGON", "obj_wagon" );
	thread say( &"GER_NORDLICHT_REUTER", &"GER_NORDLICHT_L_HALL_1", 6 );
	autosave_by_name( "hall" );
	use = getent( "trig_wagon", "targetname" );
	use trigger_on();
	use waittill( "trigger" );
	use trigger_off();
	ride();
	autosave_by_name( "ride_over" );
}

// Three barricades, and Soviets behind each; the barrels in front of them are full.
ride()
{
	wagon = getent( "wagon", "targetname" );
	gun = getent( "mg42", "targetname" );
	seat = spawn( "script_model", getent( "seat", "targetname" ).origin );
	seat setModel( "tag_origin" );
	seat linkTo( wagon );
	gun linkTo( wagon );
	level.player setOrigin( seat.origin );
	level.player playerLinkToDelta( seat, "tag_origin", 0, 180, 180, 85, 85 );
	level.player setPlayerAngles( ( 0, 0, 0 ) );
	gun useby( level.player );

	next_objective( &"GER_NORDLICHT_OBJ_RIDE", "soviet_hall_3" );
	thread play_sound_in_space( "artillery_explosion", getent( "soviet_hall_3", "targetname" ).origin );
	earthquake( 0.4, 1.5, level.player.origin, 1500 );
	thread say( &"GER_NORDLICHT_VOGT", &"GER_NORDLICHT_L_HALL_2", 4 );
	wagon.start = wagon.origin[ 0 ];
	thread runs_over( wagon );
	for ( i = 1; i <= 3; i++ )
		thread barricade( i );
	for ( i = 1; i <= 3; i++ )
	{
		men = spawn_group( "hall_wave_" + i, "soviet_hall_" + i, 380 );
		everyone_to( "ride_" + i, 140 );
		wagon rolls_to( 260 + i * 520, 75 );		// 220 short of the barricade, out of its blast
		if ( i == 1 )
			thread say( &"GER_NORDLICHT_LINDNER", &"GER_NORDLICHT_L_BARRICADE", 6 );
		while ( isdefined( getent( "barricade_" + i, "targetname" ) ) )
			wait( 0.1 );
		if ( i == 1 )
			thread say( &"GER_NORDLICHT_REUTER", &"GER_NORDLICHT_L_HALL_3", 6 );
		if ( i == 2 )
			thread say( &"GER_NORDLICHT_LINDNER", &"GER_NORDLICHT_L_HALL_4", 5 );
		wait_for_dead( men, 3, 20 );
	}
	thread say( &"GER_NORDLICHT_VOGT", &"GER_NORDLICHT_L_BRAKE", 5 );
	wagon rolls_to( 2230, 260 );
	crash( wagon, gun, seat );
}

// `front`: how far east the wagon's nose shall be; it started at 500.
rolls_to( front, speed )
{
	way = front - 500 - ( self.origin[ 0 ] - self.start );
	self moveX( way, way / speed, 0.5, 0.2 );
	self playsound( "artillery_impact" );
	self waittill( "movedone" );
}

runs_over( wagon )
{
	level endon( "wagon_gone" );
	for ( ;; )
	{
		men = getaiarray( "axis" );
		nose = 500 + wagon.origin[ 0 ] - wagon.start;
		for ( i = 0; i < men.size; i++ )
		{
			at = men[ i ].origin;
			if ( at[ 0 ] > nose - 30 && at[ 0 ] < nose + 45 && abs( at[ 1 ] - 200 ) < 62 )
				men[ i ] doDamage( 500, ( nose, 200, 40 ), level.player );
		}
		wait( 0.1 );
	}
}

barricade( number )
{
	fuel = getentarray( "fuel_" + number, "targetname" );
	for ( i = 0; i < fuel.size; i++ )
		fuel[ i ] thread fuel_hit( number );
	level waittill( "fuel_" + number );
	wood = getent( "barricade_" + number, "targetname" );
	at = fuel[ 1 ].origin;
	playFx( level._effect[ "big_blast" ], at );
	thread play_sound_in_space( "artillery_explosion", at );
	earthquake( 0.5, 1, at, 900 );
	wood delete();
	for ( i = 0; i < fuel.size; i++ )
		fuel[ i ] delete();
	radiusDamage( at + ( 0, 0, 30 ), 200, 400, 80, level.player );
}

fuel_hit( number )
{
	level endon( "fuel_" + number );
	self setCanDamage( true );
	for ( ;; )
	{
		self waittill( "damage", amount, who );
		if ( isdefined( who ) && who == level.player )		// nobody takes the shot from him
			level notify( "fuel_" + number );
	}
}

// He is thrown clear, the wagon goes into the tunnel mouth and shuts it for good.
crash( wagon, gun, seat )
{
	level notify( "wagon_gone" );
	thread fade( "white", 0.1, 1 );
	wait( 0.15 );
	level.player unlink();
	gun delete();
	seat delete();
	level.player setOrigin( getent( "thrown", "targetname" ).origin );
	level.player shellshock( "default", 4 );
	wagon moveX( 330, 0.7 );
	wait( 0.2 );
	thread fade( "white", 0.6, 0 );
	wait( 0.5 );
	rubble = getent( "rubble", "targetname" );
	at = getent( "crash", "targetname" ).origin;
	playFx( level._effect[ "big_blast" ], at );
	playFx( level._effect[ "big_blast" ], at + ( -60, 60, 40 ) );
	thread play_sound_in_space( "artillery_explosion", at );
	earthquake( 0.8, 2.5, level.player.origin, 1500 );
	level.player playRumbleOnEntity( "grenade_rumble" );
	wagon delete();
	rubble show();
	rubble solid();
	rubble disconnectpaths();
	burning = spawnFx( level._effect[ "burn" ], at + ( -40, 0, 0 ) );
	triggerFx( burning );
	men = getaiarray( "axis" );
	for ( i = 0; i < men.size; i++ )
	{
		if ( men[ i ].origin[ 0 ] > 2480 )
			men[ i ] doDamage( 500, at, level.player );
	}
	wait( 2.5 );
}

// -- 3: the stores, the gate, the rockets -----------------------------------------------------
hall_b()
{
	next_objective( &"GER_NORDLICHT_OBJ_STORES", "obj_stores" );
	everyone_to( "squad_stores", 240 );
	trigger_wait_targetname( "trig_stores" );
	say( &"GER_KELLER", &"GER_NORDLICHT_L_STORES_1", 5 );
	say( &"GER_NORDLICHT_MATTHES", &"GER_NORDLICHT_L_STORES_2", 6 );
	trigger_wait_targetname( "trig_hall_b" );
	everyone_to( "squad_shift", 260 );

	use = getent( "trig_shift", "targetname" );
	use trigger_on();
	next_objective( &"GER_NORDLICHT_OBJ_SHIFT", "obj_shift" );
	thread say( &"GER_NORDLICHT_REUTER", &"GER_NORDLICHT_L_SHIFT_1", 6 );
	use waittill( "trigger" );
	use trigger_off();
	gate = getent( "shift_gate", "targetname" );
	gate playsound( "artillery_impact" );
	gate movez( 108, 2.5, 0.8, 0.4 );
	say( &"GER_KELLER", &"GER_NORDLICHT_L_SHIFT_2", 2.5 );

	// They come while his back is turned to the hall.
	level.b_men = spawn_group( "b_wave_1", "soviet_b", 460 );
	say( &"GER_KELLER", &"GER_NORDLICHT_L_SHIFT_3", 5 );
	autosave_by_name( "shift" );
	thread say( &"GER_NORDLICHT_LINDNER", &"GER_NORDLICHT_L_B_1", 4 );
	next_objective( &"GER_NORDLICHT_OBJ_B", "obj_b" );
	everyone_to( "squad_b", 300 );
	// Nobody waits for the last man: he goes through, and the second group comes at him from the side.
	trigger_wait_targetname( "trig_side_b" );
	autosave_by_name( "rockets" );
	spawn_group( "b_wave_2", "soviet_b", 460 );
}

// -- 4: the rocket ------------------------------------------------------------------------------
launch()
{
	next_objective( &"GER_NORDLICHT_OBJ_LAUNCH", "obj_launch" );
	level.doctor = spawn_one( "doctor" );
	level.doctor thread magic_bullet_shield();
	everyone_to( "squad_launch", 260 );
	trigger_wait_targetname( "trig_launch" );
	leave_behind( 900 );
	autosave_by_name( "launch" );
	say( &"GER_NORDLICHT_HALVARD", &"GER_NORDLICHT_L_LAUNCH_1", 5 );
	say( &"GER_NORDLICHT_HALVARD", &"GER_NORDLICHT_L_LAUNCH_2", 6 );
	say( &"GER_NORDLICHT_REUTER", &"GER_NORDLICHT_L_LAUNCH_3", 4 );
	say( &"GER_NORDLICHT_HALVARD", &"GER_NORDLICHT_L_LAUNCH_4", 6 );

	use = getent( "trig_console", "targetname" );
	use trigger_on();
	next_objective( &"GER_NORDLICHT_OBJ_CONSOLE", "obj_console" );
	thread say( &"GER_NORDLICHT_HALVARD", &"GER_NORDLICHT_L_LAUNCH_5", 6 );
	use waittill( "trigger" );
	use trigger_off();

	siren = spawn( "script_origin", getent( "obj_console", "targetname" ).origin + ( 0, 0, 200 ) );
	siren playsound( "ger_siren" );
	rocket = getent( "rocket", "targetname" );
	playfx( level._effect[ "arc" ], rocket.origin + ( 0, 0, 200 ) );
	valves();
}

// The pumps press, the frozen line holds: five wheels, each as far as possible from the last.
valves()
{
	lines = [];
	lines[ 1 ] = &"GER_NORDLICHT_L_VALVE_1";
	lines[ 2 ] = &"GER_NORDLICHT_L_VALVE_2";
	lines[ 3 ] = &"GER_NORDLICHT_L_VALVE_3";
	lines[ 4 ] = &"GER_NORDLICHT_L_VALVE_4";
	lines[ 5 ] = &"GER_NORDLICHT_L_VALVE_5";
	next_objective( &"GER_NORDLICHT_OBJ_VALVES", "obj_valve_1" );
	thread time_left( 100, &"GER_NORDLICHT_TANKS", "valves_open", "@GER_NORDLICHT_BURST" );
	for ( i = 1; i <= 5; i++ )
	{
		level.valve = i;
		objective_position( level.objective_number, getent( "obj_valve_" + i, "targetname" ).origin );
		thread say( &"GER_NORDLICHT_HALVARD", lines[ i ], 5 );
		use = getent( "trig_valve_" + i, "targetname" );
		use trigger_on();
		use waittill( "trigger" );
		use trigger_off();
		wheel = getent( "valve_" + i, "targetname" );
		wheel rotateRoll( 540, 1.6, 0.3, 0.6 );
		wheel playsound( "artillery_impact" );
		playFx( level._effect[ "steam" ], wheel.origin );
		if ( i == 1 )
			spawn_group( "launch_wave_1", "soviet_launch", 450 );
		if ( i == 2 )
			spawn_group( "launch_wave_2", "soviet_launch", 450 );
		if ( i == 4 )
			spawn_group( "launch_wave_3", "soviet_launch", 450 );
	}
	level notify( "valves_open" );
	wait( 2 );
}

// -- 5: out, before it lights ---------------------------------------------------------------------
escape()
{
	gate = getent( "escape_gate", "targetname" );
	gate connectpaths();
	gate playsound( "artillery_impact" );
	gate movez( 130, 1.5, 0.5, 0 );
	autosave_by_name( "escape" );
	next_objective( &"GER_NORDLICHT_OBJ_OUT", "obj_out" );
	thread say( &"GER_NORDLICHT_HALVARD", &"GER_NORDLICHT_L_RUN", 6 );
	spawn_group( "escape_wave", "soviet_escape", 700 );
	everyone_to( "squad_out", 200 );
	thread rocket_shakes();
	thread time_left( 45, &"GER_NORDLICHT_IGNITION", "rocket_rises", "@GER_NORDLICHT_BURNT" );

	trigger_wait_targetname( "trig_out" );
	level notify( "rocket_rises" );
	leave_behind( 900 );
	rise();
	mission_over( "ger_base211" );
}

rocket_shakes()
{
	level endon( "rocket_rises" );
	for ( ;; )
	{
		earthquake( randomFloatRange( 0.15, 0.35 ), 1.2, level.player.origin, 1500 );
		playfx( level._effect[ "steam" ], getent( "rocket", "targetname" ).origin );
		wait( randomFloatRange( 1.5, 3 ) );
	}
}

// It climbs out of the hill, and where it burns out the sky opens.
rise()
{
	rocket = getent( "rocket_far", "targetname" );
	objectives_done();
	level.no_slip = true;
	level.player enableInvulnerability();		// whoever followed him out must not spoil the sight
	level.player playLocalSound( "ger_rocket" );
	earthquake( 0.5, 7, level.player.origin, 4000 );
	thread say( &"GER_NORDLICHT_REUTER", &"GER_NORDLICHT_L_OUT_1", 4 );
	nozzle = spawn( "script_model", rocket.origin );
	nozzle setModel( "tag_origin" );
	nozzle.angles = ( 90, 0, 0 );		// effects leave along the front, and this front is down
	nozzle linkTo( rocket );
	playfxontag( level._effect[ "trail" ], nozzle, "tag_origin" );
	playfxontag( level._effect[ "flame" ], nozzle, "tag_origin" );
	rocket movez( 3000, 9, 7, 0 );
	wait( 8.2 );
	fade( "white", 0.3, 1 );
	level.player freezeControls( true );
	rocket delete();
	nozzle delete();
	wait( 1 );
	say( &"GER_KELLER", &"GER_NORDLICHT_L_OUT_2", 5 );
	say( &"GER_KELLER", &"GER_NORDLICHT_L_END_1", 6 );
	say( &"GER_KELLER", &"GER_NORDLICHT_L_END_2", 6 );
	fade( "black", 1.5, 1 );
}
