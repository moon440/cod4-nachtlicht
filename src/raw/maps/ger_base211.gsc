// SPDX-License-Identifier: GPL-3.0-or-later
// Mission 4: Station 211, Antarctica, February 1952.
//
// The sky over Works Nordlicht let them out on the ice, eight years on. The station
// was theirs, and a log in Keller's own hand tells them what comes next, to the
// minute. A storm to hold, a stair into the ice, an order that has to be signed, and
// then Keller goes up in the flying disc, against three machines out on the ice.
// What is legend here and what is not stands at the top of the map's own file.
//
// Each part can be started alone: +set start storm (ice, hangar, disc).

#include maps\_utility;
#include common_scripts\utility;
#include maps\_ger;

main()
{
	level._effect[ "bolt" ] = loadfx( "ger/bolt" );
	level._effect[ "arc" ] = loadfx( "explosions/powerlines_a" );
	level._effect[ "snow" ] = loadfx( "weather/snow_wind" );
	level._effect[ "blast" ] = loadfx( "explosions/small_vehicle_explosion_nofire" );
	level._effect[ "big_blast" ] = loadfx( "explosions/large_vehicle_explosion" );
	level._effect[ "burn" ] = loadfx( "fire/firelp_large_pm" );
	precacheShader( "black" );
	precacheShader( "white" );
	precacheItem( "ger_blitz" );
	precacheItem( "ger_rocket" );
	precacheModel( "vehicle_bm21_mobile_cover_dstry" );
	precache_text();

	init_before_load();
	default_start( ::start_plateau );
	add_start( "storm", ::start_storm, &"GER_BASE211_START_STORM" );
	add_start( "ice", ::start_ice, &"GER_BASE211_START_ICE" );
	add_start( "hangar", ::start_hangar, &"GER_BASE211_START_HANGAR" );
	add_start( "disc", ::start_disc, &"GER_BASE211_START_DISC" );
	maps\_load::main();
	init_after_load();

	level.squad = [];
	getent( "trig_log", "targetname" ) trigger_off();
	getent( "trig_sign", "targetname" ) trigger_off();
	getent( "trig_board", "targetname" ) trigger_off();
	level.player takeWeapon( "beretta" );
	level.player giveWeapon( "ger_blitz" );
	thread storm();
	thread time_slip( 5 );
	thread blitzgewehr();
	radio_on( "radio_mess", "ger_radio_koeniggraetzer" );
	thread hidden_file( 1, &"GER_BASE211_L_FILE_1" );
	thread hidden_file( 2, &"GER_BASE211_L_FILE_2" );
	thread hidden_file( 3, &"GER_BASE211_L_FILE_3" );
	thread hidden_room( &"GER_BASE211_L_ROOM" );
}

// Every text a HUD element shows has to be known before the level starts.
precache_text()
{
	precacheString( &"GER_BASE211_INTRO_TITLE" );
	precacheString( &"GER_BASE211_INTRO_PLACE" );
	precacheString( &"GER_BASE211_INTRO_WHO" );
	precacheString( &"GER_BASE211_REUTER" );
	precacheString( &"GER_BASE211_LINDNER" );
	precacheString( &"GER_BASE211_MATTHES" );
	precacheString( &"GER_BASE211_VOGT" );
	precacheString( &"GER_BASE211_HALVARD" );
	precacheString( &"GER_BASE211_L_ICE_1" );
	precacheString( &"GER_BASE211_L_ICE_2" );
	precacheString( &"GER_BASE211_L_HUT_1" );
	precacheString( &"GER_BASE211_L_HUT_2" );
	precacheString( &"GER_BASE211_L_LOG_1" );
	precacheString( &"GER_BASE211_L_LOG_2" );
	precacheString( &"GER_BASE211_L_STORM_1" );
	precacheString( &"GER_BASE211_L_STORM_2" );
	precacheString( &"GER_BASE211_L_DOWN" );
	precacheString( &"GER_BASE211_L_HANGAR_1" );
	precacheString( &"GER_BASE211_L_HANGAR_2" );
	precacheString( &"GER_BASE211_L_HANGAR_3" );
	precacheString( &"GER_BASE211_L_SIGN_1" );
	precacheString( &"GER_BASE211_L_SIGN_2" );
	precacheString( &"GER_BASE211_L_SIGN_3" );
	precacheString( &"GER_BASE211_L_ENTER" );
	precacheString( &"GER_BASE211_CONTROLS" );
	precacheString( &"GER_BASE211_GATE" );
	precacheString( &"GER_BASE211_L_DISC_1" );
	precacheString( &"GER_BASE211_L_DISC_2" );
	precacheString( &"GER_BASE211_L_DISC_3" );
	precacheString( &"GER_BASE211_L_AIR_1" );
	precacheString( &"GER_BASE211_L_ONE" );
	precacheString( &"GER_BASE211_L_TWO" );
	precacheString( &"GER_BASE211_L_END_1" );
	precacheString( &"GER_BASE211_L_END_2" );
	precacheString( &"GER_BASE211_L_FILE_1" );
	precacheString( &"GER_BASE211_L_FILE_2" );
	precacheString( &"GER_BASE211_L_FILE_3" );
	precacheString( &"GER_BASE211_L_ROOM" );
}

start_plateau()	{ play_from( 1 ); }
start_storm()	{ teleport_player( "squad_huts" );	play_from( 2 ); }
start_ice()		{ teleport_player( "squad_way" );	play_from( 3 ); }
start_hangar()	{ teleport_player( "obj_hall" );	play_from( 4 ); }
start_disc()	{ teleport_player( "squad_hangar" );	play_from( 5 ); }

play_from( part )
{
	wait( 0.1 );		// the soldiers' scripts are ready one frame after _load
	level.officer = spawn_one( "officer" );
	level.officer thread magic_bullet_shield();
	level.squad = spawn_group( "squad" );
	for ( i = 0; i < level.squad.size; i++ )
		level.squad[ i ] thread magic_bullet_shield();		// they have names, and lines to the end
	squad_aim( 0.35 );

	if ( part <= 1 )
		plateau();
	if ( part <= 2 )
		hold_the_huts();
	if ( part <= 3 )
		into_the_ice();
	if ( part <= 4 )
		order();
	fly();
}

// Outside one sees little more than a hundred paces, and snow flies past; under the
// ice the air is clear.
storm()
{
	outside = undefined;
	for ( ;; )
	{
		at = level.player.origin;
		if ( isdefined( level.sail ) )
		{
			setExpFog( 1200, 5600, 0.62, 0.7, 0.8, 1 );		// above the worst of it
			return;
		}
		now = at[ 0 ] < 700;
		if ( !isdefined( outside ) || now != outside )
		{
			outside = now;
			if ( outside )
				setExpFog( 200, 1100, 0.8, 0.85, 0.9, 1 );
			else
				setExpFog( 500, 3600, 0.3, 0.42, 0.52, 3 );
		}
		if ( outside && !under_a_roof( at ) )
			playfx( level._effect[ "snow" ], at + ( 0, 0, 300 ), at + ( 0, 0, 350 ) );
		wait( 0.1 );
	}
}

under_a_roof( at )
{
	if ( at[ 0 ] > -1180 && at[ 0 ] < -780 && at[ 1 ] > 280 && at[ 1 ] < 620 )
		return true;
	return at[ 0 ] > -940 && at[ 0 ] < -620 && at[ 1 ] > -700 && at[ 1 ] < -420;
}

// -- 1: five plates ---------------------------------------------------------------------
plateau()
{
	fade( "white", 0.05, 1 );
	lines = [];
	lines[ lines.size ] = &"GER_BASE211_INTRO_TITLE";
	lines[ lines.size ] = &"GER_BASE211_INTRO_PLACE";
	lines[ lines.size ] = &"GER_BASE211_INTRO_WHO";
	thread maps\_introscreen::introscreen_feed_lines( lines );
	thread fade( "white", 4, 0 );

	next_objective( &"GER_BASE211_OBJ_MESS", "obj_mess" );
	say( &"GER_BASE211_REUTER", &"GER_BASE211_L_ICE_1", 5 );
	everyone_to( "squad_huts", 240 );
	thread say( &"GER_BASE211_LINDNER", &"GER_BASE211_L_ICE_2", 6 );
	trigger_wait_targetname( "trig_huts" );
	autosave_by_name( "huts" );
	say( &"GER_BASE211_MATTHES", &"GER_BASE211_L_HUT_1", 5 );

	use = getent( "trig_log", "targetname" );
	use trigger_on();
	next_objective( &"GER_BASE211_OBJ_LOG", "obj_log" );
	thread say( &"GER_BASE211_REUTER", &"GER_BASE211_L_HUT_2", 5 );
	use waittill( "trigger" );
	use trigger_off();
	say( &"GER_KELLER", &"GER_BASE211_L_LOG_1", 7 );
	say( &"GER_BASE211_VOGT", &"GER_BASE211_L_LOG_2", 4 );
}

// -- 2: what the log said ------------------------------------------------------------------
hold_the_huts()
{
	next_objective( &"GER_BASE211_OBJ_GUN", "obj_gun" );
	everyone_to( "squad_huts", 260 );
	autosave_by_name( "log" );
	wait( 14 );		// time to find the gun and a place behind the snow
	thread say( &"GER_BASE211_LINDNER", &"GER_BASE211_L_STORM_1", 6 );
	fight_wave( "storm_wave_1", "soviet_west", 460, 1, 100 );
	autosave_by_name( "storm_1" );
	thread say( &"GER_BASE211_REUTER", &"GER_BASE211_L_STORM_2", 6 );
	spawn_group( "storm_wave_2", "soviet_south", 420 );		// nobody has to stay for these
}

// -- 3: down -----------------------------------------------------------------------------------
into_the_ice()
{
	next_objective( &"GER_BASE211_OBJ_DOWN", "obj_down" );
	everyone_to( "squad_way", 260 );
	thread say( &"GER_KELLER", &"GER_BASE211_L_DOWN", 6 );
	trigger_wait_targetname( "trig_way" );
	leave_behind( 1200 );
	everyone_to( "squad_stair", 220 );
	trigger_wait_targetname( "trig_stair" );
	spawn_group( "hall_wave", "soviet_hall", 340 );
	autosave_by_name( "stair" );
	trigger_wait_targetname( "trig_hall" );
	everyone_to( "squad_hall", 300 );
}

// -- 4: the order ---------------------------------------------------------------------------------
order()
{
	next_objective( &"GER_BASE211_OBJ_DOCTOR", "obj_doctor" );
	level.doctor = spawn_one( "doctor" );
	level.doctor thread magic_bullet_shield();
	everyone_to( "squad_hangar", 280 );
	trigger_wait_targetname( "trig_hangar" );
	leave_behind( 900 );
	autosave_by_name( "hangar" );
	say( &"GER_BASE211_VOGT", &"GER_BASE211_L_HANGAR_1", 3 );
	say( &"GER_BASE211_HALVARD", &"GER_BASE211_L_HANGAR_2", 6 );
	say( &"GER_BASE211_HALVARD", &"GER_BASE211_L_HANGAR_3", 6 );

	use = getent( "trig_sign", "targetname" );
	use trigger_on();
	next_objective( &"GER_BASE211_OBJ_SIGN", "obj_sign" );
	thread sign_talk();
	use waittill( "trigger" );
	level notify( "signed" );
	use trigger_off();
	say( &"GER_BASE211_HALVARD", &"GER_BASE211_L_SIGN_3", 6 );
	autosave_by_name( "signed" );
}

sign_talk()
{
	level endon( "signed" );
	say( &"GER_KELLER", &"GER_BASE211_L_SIGN_1", 6 );
	say( &"GER_BASE211_HALVARD", &"GER_BASE211_L_SIGN_2", 5 );
}

// -- 5: the disc --------------------------------------------------------------------------------
// The other missions end at a Bell. Here Keller flies: the disc goes where he looks, the
// fire button throws lightning, the aim button holds it still. He sits under its belly,
// so nothing hides the ground.
fly()
{
	if ( !isdefined( level.doctor ) )		// a test started here
	{
		level.doctor = spawn_one( "doctor" );
		level.doctor thread magic_bullet_shield();
	}
	use = getent( "trig_board", "targetname" );
	use trigger_on();
	next_objective( &"GER_BASE211_OBJ_BOARD", "obj_board" );
	thread boarding_talk();
	use waittill( "trigger" );
	use trigger_off();
	level notify( "aboard" );
	level.player enableInvulnerability();
	thread play_sound_in_space( "artillery_explosion", level.player.origin );
	fade( "black", 1.2, 1 );
	leave_behind( 0 );

	disc = getent( "disc", "targetname" );
	seat = spawn( "script_model", getent( "sky_start", "targetname" ).origin );
	seat setModel( "tag_origin" );
	seat.angles = ( 0, 180, 0 );
	disc.origin = seat.origin + ( 0, 0, 96 );
	disc rotateVelocity( ( 0, 70, 0 ), 900 );
	level.sail = ( 0, 0, 0 );
	level.player disableWeapons();
	level.player setOrigin( seat.origin );
	level.player playerLinkToDelta( seat, "tag_origin", 0, 180, 180, 85, 85 );		// linkTo() would hold his head still
	level.player setPlayerAngles( ( 12, 180, 0 ) );
	level.player allowCrouch( false );
	level.player allowProne( false );
	dot = aim_dot();
	riflemen = spawn_group( "gate_guard" );
	for ( i = 0; i < riflemen.size; i++ )
	{
		riflemen[ i ].maxsightdistsqrd = 1700 * 1700;		// else all fifteen shoot across the whole field
		riflemen[ i ].baseaccuracy = 0.18;
	}
	level.gates = getentarray( "gate", "targetname" );
	level.gates_left = level.gates.size;
	level.trucks = getentarray( "field_truck", "targetname" );
	for ( i = 0; i < level.trucks.size; i++ )
	{
		level.trucks[ i ] thread drives();
		level.trucks[ i ] thread shoots_rockets();
	}
	thread steers( seat, disc );
	thread guns();
	next_objective( &"GER_BASE211_OBJ_BURN", nearest_gate().script_noteworthy );
	fade( "black", 1.5, 0 );
	level.player disableInvulnerability();
	setSavedDvar( "player_damageMultiplier", getDvarFloat( "player_damageMultiplier" ) * 0.5 );		// he sits behind steel:
	anim.player_attacker_accuracy *= 0.3;		// rifles sting, rockets hurt, and those he can fly away from
	level.player.attackerAccuracy = anim.player_attacker_accuracy;
	thread found( &"GER_BASE211_CONTROLS" );
	thread say( &"GER_BASE211_REUTER", &"GER_BASE211_L_AIR_1", 5 );
	thread time_left( 170, &"GER_BASE211_GATE", "gates_burnt", "@GER_BASE211_TOO_LATE" );

	while ( level.gates_left > 0 )
	{
		level waittill( "gate_burns" );
		if ( level.gates_left == 2 )
			thread say( &"GER_BASE211_HALVARD", &"GER_BASE211_L_ONE", 5 );
		if ( level.gates_left == 1 )
			thread say( &"GER_BASE211_LINDNER", &"GER_BASE211_L_TWO", 5 );
		if ( level.gates_left > 0 )
			objective_position( level.objective_number, nearest_gate().origin );
	}
	level notify( "gates_burnt" );
	dot destroy();
	the_sky_opens( seat, disc );
}

boarding_talk()
{
	level endon( "aboard" );
	say( &"GER_BASE211_HALVARD", &"GER_BASE211_L_DISC_1", 5 );
	say( &"GER_BASE211_REUTER", &"GER_BASE211_L_DISC_2", 4 );
	say( &"GER_BASE211_HALVARD", &"GER_BASE211_L_DISC_3", 6 );
}

aim_dot()
{
	dot = newHudElem();
	dot.alignX = "center";
	dot.alignY = "middle";
	dot.horzAlign = "center";
	dot.vertAlign = "middle";
	dot.color = ( 0.55, 0.8, 1 );
	dot.alpha = 0.9;
	dot setShader( "white", 4, 4 );
	return dot;
}

nearest_gate()
{
	best = undefined;
	for ( i = 0; i < level.gates.size; i++ )
	{
		if ( isdefined( level.gates[ i ].burnt ) )
			continue;
		if ( !isdefined( best ) || distance( level.gates[ i ].origin, level.player.origin ) < distance( best.origin, level.player.origin ) )
			best = level.gates[ i ];
	}
	return best;
}

// The disc and the seat below it are moved by the same steps, a little ahead of where
// they are, so that neither ever stands still between two of them.
steers( seat, disc )
{
	level endon( "gates_burnt" );
	speed = 0;
	for ( ;; )
	{
		want = 620;
		if ( level.player adsButtonPressed() )
			want = 0;
		speed += ( want - speed ) * 0.07;
		angles = level.player getPlayerAngles();
		level.sail = vector_multiply( anglesToForward( ( 0, angles[ 1 ], 0 ) ), speed );
		to = seat.origin + vector_multiply( level.sail, 0.25 );
		// the edge of the ice field, and a slow swell
		to = ( max( -8500, min( -3500, to[ 0 ] ) ), max( -2100, min( 2100, to[ 1 ] ) ), 430 + 30 * sin( gettime() * 0.06 ) );
		seat moveTo( to, 0.25 );
		seat rotateTo( ( 0, angles[ 1 ], 0 ), 0.25 );		// so that he can look all the way round
		disc moveTo( to + ( 0, 0, 96 ), 0.25 );
		wait( 0.05 );
	}
}

guns()
{
	level endon( "gates_burnt" );
	for ( ;; )
	{
		wait( 0.05 );
		if ( !level.player attackButtonPressed() )
			continue;
		angles = level.player getPlayerAngles();
		eye = level.player getEye();
		hit = bulletTrace( eye, eye + vector_multiply( anglesToForward( angles ), 7000 ), true, level.player );
		at = hit[ "position" ];
		if ( distance( at, eye ) < 280 )
			continue;		// into the disc itself
		blitz_bolt( eye + vector_multiply( anglesToRight( angles ), 26 ) - ( 0, 0, 24 ), at );
		level.player playLocalSound( "ger_blitz_fire" );
		if ( at[ 2 ] > 330 )		// the sky
		{
			wait( 0.3 );
			continue;
		}
		playFx( level._effect[ "blast" ], at );
		thread play_sound_in_space( "ger_blitz_hit", at );
		radiusDamage( at + ( 0, 0, 24 ), 200, 300, 90, level.player );
		struck( at );
		wait( 0.3 );
	}
}

// What the lightning does to machines and trucks.
struck( at )
{
	for ( i = 0; i < level.gates.size; i++ )
	{
		gate = level.gates[ i ];
		if ( isdefined( gate.burnt ) || distance( at, gate.origin ) > 260 )
			continue;
		if ( !isdefined( gate.hits ) )
			gate.hits = 0;
		gate.hits++;
		playFx( level._effect[ "arc" ], gate.origin );
		if ( gate.hits >= 8 )
			gate thread gate_burns();
	}
	for ( i = 0; i < level.trucks.size; i++ )
	{
		truck = level.trucks[ i ];
		if ( isdefined( truck.burnt ) || distance( at, truck.origin + ( 0, 0, 50 ) ) > 200 )
			continue;
		if ( !isdefined( truck.hits ) )
			truck.hits = 0;
		truck.hits++;
		if ( truck.hits >= 2 )
			truck thread truck_burns();
	}
}

gate_burns()
{
	self.burnt = true;
	level.gates_left--;
	parts = getentarray( self.script_noteworthy + "_part", "targetname" );
	for ( i = 0; i < parts.size; i++ )
	{
		playFx( level._effect[ "big_blast" ], parts[ i ].origin );
		parts[ i ] delete();
	}
	thread play_sound_in_space( "artillery_explosion", self.origin );
	earthquake( 0.5, 2, level.player.origin, 4000 );
	radiusDamage( self.origin, 500, 400, 100, level.player );
	thread keeps_burning( self.origin - ( 0, 0, 70 ) );
	level notify( "gate_burns" );
}

keeps_burning( at )
{
	burning = spawnFx( level._effect[ "burn" ], at );
	triggerFx( burning );
}

// -- the trucks: up and down their tracks, with rockets under the canvas
drives()
{
	self endon( "wrecked" );
	from = self.origin;
	to = getent( self.target, "targetname" ).origin;
	for ( ;; )
	{
		self rotateTo( vectorToAngles( to - from ), 1.2 );
		self waittill( "rotatedone" );
		self moveTo( to, distance( from, to ) / 340, 1, 1 );
		self waittill( "movedone" );
		back = from;
		from = to;
		to = back;
	}
}

shoots_rockets()
{
	self endon( "wrecked" );
	level endon( "gates_burnt" );
	wait( randomFloatRange( 3, 8 ) );
	for ( ;; )
	{
		// Some are aimed at where he is, some at where he will be: only turning helps.
		if ( distance( self.origin, level.player.origin ) < 3000 )
			magicBullet( "ger_rocket", self.origin + ( 0, 0, 160 ), level.player getEye() + vector_multiply( level.sail, randomFloatRange( 0, 1.4 ) ) );
		wait( randomFloatRange( 4, 8 ) );
	}
}

truck_burns()
{
	self.burnt = true;
	self notify( "wrecked" );
	self moveTo( self.origin, 0.05 );
	self setModel( "vehicle_bm21_mobile_cover_dstry" );
	playFx( level._effect[ "big_blast" ], self.origin );
	thread play_sound_in_space( "artillery_explosion", self.origin );
	radiusDamage( self.origin + ( 0, 0, 40 ), 320, 300, 80, level.player );
	keeps_burning( self.origin + ( 0, 0, 40 ) );
}

// With their machines gone nothing holds the sky shut any more: the disc rises into it.
the_sky_opens( seat, disc )
{
	level.no_slip = true;
	level.player enableInvulnerability();
	objectives_done();
	thread say( &"GER_BASE211_HALVARD", &"GER_BASE211_L_ENTER", 7 );
	seat moveTo( seat.origin + ( 0, 0, 640 ), 8, 4, 0 );
	disc moveTo( disc.origin + ( 0, 0, 640 ), 8, 4, 0 );
	for ( i = 0; i < 28; i++ )
	{
		eye = level.player getEye();
		angles = level.player getPlayerAngles();
		ahead = eye + vector_multiply( anglesToForward( ( 0, angles[ 1 ] + randomFloatRange( -50, 50 ), 0 ) ), randomFloatRange( 300, 900 ) );
		blitz_bolt( ahead + ( 0, 0, 700 ), ahead + ( randomFloatRange( -200, 200 ), randomFloatRange( -200, 200 ), -300 ) );
		if ( i % 4 == 0 )
			level.player playLocalSound( "ger_blitz_hit" );
		earthquake( 0.1 + i * 0.015, 0.4, level.player.origin, 1500 );
		wait( 0.25 );
	}
	into_the_bell();
	say( &"GER_KELLER", &"GER_BASE211_L_END_1", 6 );
	say( &"GER_KELLER", &"GER_BASE211_L_END_2", 6 );
	mission_over( "ger_tunguska" );
}
