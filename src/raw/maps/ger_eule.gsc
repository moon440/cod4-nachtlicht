// SPDX-License-Identifier: GPL-3.0-or-later
// Mission 2: Owl Mountains, November 1938.
//
// The Bell throws Keller and the squad back to the dig where it was found.
// Soviet raiders are there first and mean to bury it. Keller goes ahead alone and
// unseen: yard, shaft, three fuses. Then the cavern, and after the commissar.
//
// Each part can be started alone: +set start yard (adit, charges, bell, chase).

#include maps\_utility;
#include common_scripts\utility;
#include maps\_ger;
#include maps\_ger_sneak;

main()
{
	level._effect[ "ceiling_dust" ] = loadfx( "dust/dust_ceiling_ash_large" );
	level._effect[ "spark" ] = loadfx( "explosions/sparks_a" );
	level._effect[ "arc" ] = loadfx( "explosions/powerlines_a" );
	level._effect[ "snow" ] = loadfx( "weather/snow_light" );
	precacheShader( "black" );
	precacheShader( "white" );
	precache_text();

	init_before_load();
	sneak_precache();
	default_start( ::start_snow );
	add_start( "yard", ::start_yard, &"GER_EULE_START_YARD" );
	add_start( "adit", ::start_adit, &"GER_EULE_START_ADIT" );
	add_start( "charges", ::start_charges, &"GER_EULE_START_CHARGES" );
	add_start( "bell", ::start_bell, &"GER_EULE_START_BELL" );
	add_start( "chase", ::start_chase, &"GER_EULE_START_CHASE" );
	maps\_load::main();
	init_after_load();

	sneak_anims();
	level.squad = [];
	setExpFog( 700, 4200, 0.62, 0.68, 0.76, 0 );
	for ( i = 1; i <= 3; i++ )
		getent( "trig_charge_" + i, "targetname" ) trigger_off();
	thread snowfall();
	thread time_slip( 5 );
	radio_on( "radio_hut", "ger_radio_alte_kameraden" );
	thread hidden_file( 1, &"GER_EULE_L_FILE_1" );
	thread hidden_file( 2, &"GER_EULE_L_FILE_2" );
	thread hidden_room( &"GER_EULE_L_ROOM" );
}

// Every text a HUD element shows has to be known before the level starts.
precache_text()
{
	precacheString( &"GER_EULE_INTRO_TITLE" );
	precacheString( &"GER_EULE_INTRO_PLACE" );
	precacheString( &"GER_EULE_INTRO_WHO" );
	precacheString( &"GER_EULE_REUTER" );
	precacheString( &"GER_EULE_LINDNER" );
	precacheString( &"GER_EULE_HALVARD" );
	precacheString( &"GER_EULE_KELLER" );
	precacheString( &"GER_EULE_L_WAKE_1" );
	precacheString( &"GER_EULE_L_WAKE_2" );
	precacheString( &"GER_EULE_L_HUT_1" );
	precacheString( &"GER_EULE_L_HUT_2" );
	precacheString( &"GER_EULE_L_HUT_3" );
	precacheString( &"GER_EULE_L_ADIT" );
	precacheString( &"GER_EULE_L_CHARGES" );
	precacheString( &"GER_EULE_L_FILE_1" );
	precacheString( &"GER_EULE_L_FILE_2" );
	precacheString( &"GER_EULE_L_ROOM" );
	precacheString( &"GER_EULE_L_DOC_1" );
	precacheString( &"GER_EULE_L_DOC_2" );
	precacheString( &"GER_EULE_L_DOC_3" );
	precacheString( &"GER_EULE_L_DOC_3B" );
	precacheString( &"GER_EULE_L_DOC_4" );
	precacheString( &"GER_EULE_L_DOC_5" );
	precacheString( &"GER_EULE_FUSES" );
	precacheString( &"GER_EULE_TRUCK" );
	precacheString( &"GER_EULE_L_QUIET" );
	precacheString( &"GER_EULE_L_ALARM" );
	precacheString( &"GER_EULE_L_UNSEEN" );
	precacheString( &"GER_EULE_L_LIT" );
	precacheString( &"GER_EULE_L_RUN" );
	precacheString( &"GER_EULE_L_DISC" );
	precacheString( &"GER_EULE_L_END_1" );
	precacheString( &"GER_EULE_L_END_2" );
}

// -- where a test can begin ---------------------------------------------------
start_snow()	{ thread play_from( 1 ); }
start_yard()	{ teleport_player( "squad_hut" );	thread play_from( 2 ); }
start_adit()	{ teleport_player( "squad_adit" );	thread play_from( 3 ); }
start_charges()	{ teleport_player( "obj_shaft" );	thread play_from( 4 ); }
start_bell()	{ teleport_player( "obj_doctor" );	thread play_from( 5 ); }
start_chase()	{ teleport_player( "squad_cavern" );	thread play_from( 6 ); }

play_from( part )
{
	wait( 0.1 );		// the soldiers' scripts are ready one frame after _load
	level.officer = spawn_one( "officer" );
	level.officer thread magic_bullet_shield();
	level.squad = spawn_group( "squad" );
	for ( i = 0; i < level.squad.size; i++ )
		level.squad[ i ] thread magic_bullet_shield();		// they have names, and lines to the end

	if ( part <= 1 )
		snow();
	if ( part <= 2 )
		yard();
	if ( part <= 3 )
		adit();
	if ( part <= 4 )
		charges();
	if ( part <= 5 )
		cavern();
	chase();
}

// Snow falls round the player as long as he is under the open sky.
snowfall()
{
	for ( ;; )
	{
		at = level.player.origin;
		hut = at[ 0 ] > -1712 && at[ 0 ] < -1448 && at[ 1 ] > 368 && at[ 1 ] < 612;
		if ( at[ 1 ] > 1516 || at[ 0 ] < 400 && !hut )
			playfx( level._effect[ "snow" ], at + ( 0, 0, 300 ), at + ( 0, 0, 350 ) );
		wait( 0.1 );
	}
}

// -- 1: the wrong year ------------------------------------------------------------
snow()
{
	fade( "white", 0.05, 1 );
	lines = [];
	lines[ lines.size ] = &"GER_EULE_INTRO_TITLE";
	lines[ lines.size ] = &"GER_EULE_INTRO_PLACE";
	lines[ lines.size ] = &"GER_EULE_INTRO_WHO";
	thread maps\_introscreen::introscreen_feed_lines( lines );
	thread fade( "white", 4, 0 );

	next_objective( &"GER_EULE_OBJ_HUT", "obj_hut" );
	say( &"GER_EULE_REUTER", &"GER_EULE_L_WAKE_1", 5 );
	everyone_to( "squad_hut", 260 );
	thread say( &"GER_EULE_LINDNER", &"GER_EULE_L_WAKE_2", 5 );

	trigger_wait_targetname( "trig_hut" );
	quiet_yard();
	thread hut_talk();
}

// Nobody has to stand and listen: the yard is open from the first word on.
hut_talk()
{
	say( &"GER_EULE_REUTER", &"GER_EULE_L_HUT_1", 6 );
	say( &"GER_EULE_KELLER", &"GER_EULE_L_HUT_2", 5 );
	autosave_by_name( "hut" );
	say( &"GER_KELLER", &"GER_L_SLIP_1", 5 );
	say( &"GER_KELLER", &"GER_L_SLIP_2", 7 );
}

// -- 2: the yard, quietly ----------------------------------------------------------
// Every mission is about something of its own, and this one is about not
// being seen. Whoever is seen has the old fight: the raiders come out of the mountain
// and the squad joins in.
quiet_yard()
{
	sneak_begin();
	guards( "yard_guard" );
	guards( "adit_guard" );
	squad_waits( true );
	give_quiet_pistol();
	thread yard_alarm();
}

// While Keller is alone the others neither shoot nor are looked for.
squad_waits( yes )
{
	for ( i = 0; i < level.squad.size; i++ )
	{
		level.squad[ i ].ignoreall = yes;
		level.squad[ i ].ignoreme = yes;
	}
	level.officer.ignoreall = yes;
	level.officer.ignoreme = yes;
}

yard_alarm()
{
	level endon( "sneak_over" );
	level waittill( "alarm" );
	thread play_sound_in_space( "ger_siren", ( -100, 0, 200 ) );
	thread say( &"GER_EULE_REUTER", &"GER_EULE_L_ALARM", 5 );
	squad_waits( false );
	everyone_to( "squad_yard", 300 );
	spawn_group( "yard_wave_2", "soviet_yard_back", 380 );
}

yard()
{
	if ( !isdefined( level.guards ) )		// a test started here
		quiet_yard();
	next_objective( &"GER_EULE_OBJ_QUIET", "obj_adit" );
	thread orders();
	trigger_wait_targetname( "trig_adit" );
	if ( !level.alarmed )
		clear_yard();
	everyone_to( "squad_adit", 220 );
	autosave_by_name( "adit" );
}

orders()
{
	if ( !level.alarmed )
		thread found( &"GER_SEEN_BAR" );
	say( &"GER_EULE_REUTER", &"GER_EULE_L_QUIET", 6 );
	say( &"GER_EULE_REUTER", &"GER_EULE_L_HUT_3", 6 );
}

// The guards he slipped past are left to the squad, out of sight behind him.
clear_yard()
{
	for ( i = 0; i < level.guards.size; i++ )
	{
		if ( isalive( level.guards[ i ] ) && level.guards[ i ].origin[ 0 ] < 340 )
			level.guards[ i ] delete();
	}
}

// -- 3: into the mountain ------------------------------------------------------------
adit()
{
	if ( !isdefined( level.guards ) )		// a test started here
	{
		sneak_begin();
		guards( "adit_guard" );
		squad_waits( true );
		give_quiet_pistol();
	}
	next_objective( &"GER_EULE_OBJ_SHAFT", "obj_shaft" );
	if ( level.alarmed )
		thread say( &"GER_EULE_REUTER", &"GER_EULE_L_ADIT", 5 );
	else
		thread say( &"GER_EULE_KELLER", &"GER_EULE_L_UNSEEN", 5 );
	trigger_wait_targetname( "trig_shaft" );
	leave_behind( 500 );
	everyone_to( "squad_shaft", 220 );
	autosave_by_name( "shaft" );
}

// -- 4: three fuses ---------------------------------------------------------------------
// Nobody down here heard what happened above. Quietly there is time enough; after an
// alarm they light the fuses.
charges()
{
	sneak_begin();
	guards( "gallery_guard" );
	squad_waits( true );
	give_quiet_pistol();
	thread gallery_alarm();
	thread say( &"GER_EULE_REUTER", &"GER_EULE_L_CHARGES", 6 );
	cut_fuse( 1, &"GER_EULE_OBJ_CHARGE_1" );
	cut_fuse( 2, &"GER_EULE_OBJ_CHARGE_2" );
	cut_fuse( 3, &"GER_EULE_OBJ_CHARGE_3" );
	level notify( "fuses_cut" );
	sneak_end();
	squad_waits( false );
	wake_guards();
}

gallery_alarm()
{
	level endon( "fuses_cut" );
	level waittill( "alarm" );
	thread play_sound_in_space( "ger_siren", ( 2300, 0, -40 ) );
	thread say( &"GER_EULE_LINDNER", &"GER_EULE_L_LIT", 5 );
	thread time_left( 75, &"GER_EULE_FUSES", "fuses_cut", "@GER_EULE_BURIED" );
	squad_waits( false );
	squad_aim( 0.35 );
	everyone_to( "squad_gallery", 320 );
	spawn_group( "gallery_wave_2", "soviet_gallery", 340 );
}

cut_fuse( number, text )
{
	next_objective( text, "obj_charge_" + number );
	use = getent( "trig_charge_" + number, "targetname" );
	use trigger_on();
	use waittill( "trigger" );
	use trigger_off();
	playfx( level._effect[ "spark" ], getent( "obj_charge_" + number, "targetname" ).origin );
	autosave_by_name( "charge_" + number );
}

// -- 5: the Bell, seven years younger ----------------------------------------------------
cavern()
{
	next_objective( &"GER_EULE_OBJ_DOCTOR", "obj_doctor" );
	level.doctor = spawn_one( "doctor" );
	level.doctor thread magic_bullet_shield();
	level.doctor.ignoreme = true;
	men = spawn_group( "cavern_guard", "soviet_cavern", 340 );
	squad_aim( 0.6 );
	everyone_to( "squad_cavern", 260 );
	trigger_wait_targetname( "trig_cavern" );
	wait_for_dead( men, 0, 60 );
	autosave_by_name( "cavern" );
	say( &"GER_EULE_HALVARD", &"GER_EULE_L_DOC_1", 4 );
	say( &"GER_EULE_REUTER", &"GER_EULE_L_DOC_2", 4 );
	say( &"GER_EULE_HALVARD", &"GER_EULE_L_DOC_3", 4 );
	say( &"GER_EULE_HALVARD", &"GER_EULE_L_DOC_3B", 6 );
	say( &"GER_EULE_HALVARD", &"GER_EULE_L_DOC_4", 5 );
}

// -- 6: after the commissar ------------------------------------------------------------
// Through the ravine to his truck. He waits behind each bend until the player is near,
// and runs on; the clock is the truck's engine.
chase()
{
	next_objective( &"GER_EULE_OBJ_CHASE", "obj_truck" );
	thread say( &"GER_EULE_REUTER", &"GER_EULE_L_RUN", 4 );
	spawner = getent( "thief", "targetname" );
	spawner.count = 1;
	thief = spawner spawn_ai();		// not spawn_group(): his death must not turn the others back
	thread count_kill( thief );
	thief.ignoreall = true;
	for ( i = 1; i <= 3; i++ )
		thread rear_guard( i );
	trigger_wait_targetname( "trig_breach" );
	thread time_left( 100, &"GER_EULE_TRUCK", "thief_down", "@GER_EULE_GONE" );
	thief thread flees();
	at = thief.origin;
	while ( isalive( thief ) )
	{
		at = thief.origin;
		wait( 0.05 );
	}
	level notify( "thief_down" );
	the_disc( at );
}

flees()
{
	self endon( "death" );
	for ( i = 1; i <= 4; i++ )
	{
		self.ignoreall = true;
		self.goalradius = 40;
		self setGoalPos( getent( "flight_" + i, "targetname" ).origin );
		self waittill( "goal" );
		self.ignoreall = false;
		while ( distance( level.player.origin, self.origin ) > 620 )
			wait( 0.2 );
	}
}

rear_guard( number )
{
	trigger_wait_targetname( "trig_rear_" + number );
	spawn_group( "rear_" + number, "rear_goal_" + number, 260 );
}

// What the frozen man wore. Two of one thing in one place: the Bell needs nobody to
// step into it this time.
the_disc( at )
{
	place = getent( "obj_disc", "targetname" );
	place.origin = at + ( 0, 0, 12 );
	next_objective( &"GER_EULE_OBJ_DISC", "obj_disc" );
	while ( distance( level.player.origin, at ) > 72 )
	{
		playfx( level._effect[ "spark" ], place.origin );
		for ( i = 0; i < 16 && distance( level.player.origin, at ) > 72; i++ )
			wait( 0.05 );
	}
	level.no_slip = true;
	level.player enableInvulnerability();
	objectives_done();
	level.player playLocalSound( "ger_slip_in" );
	visionSetNaked( "ger_slip", 2 );
	say( &"GER_EULE_KELLER", &"GER_EULE_L_DOC_5", 4 );
	earthquake( 0.3, 5, level.player.origin, 1500 );
	say( &"GER_EULE_KELLER", &"GER_EULE_L_DISC", 5 );
	into_the_bell();
	say( &"GER_EULE_KELLER", &"GER_EULE_L_END_1", 5 );
	say( &"GER_EULE_KELLER", &"GER_EULE_L_END_2", 6 );
	mission_over( "ger_nordlicht" );
}
