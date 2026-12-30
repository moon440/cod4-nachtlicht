// SPDX-License-Identifier: GPL-3.0-or-later
// What all missions of the campaign share: the player's kit, spoken lines as
// text, waves of enemies, objectives. The Germans are the team "allies" and the
// Soviets "axis": single player ties the player to "allies".

#include maps\_utility;
#include common_scripts\utility;

// Before maps\_load::main().
init_before_load()
{
	level.dodgeloadout = true;		// _loadout.gsc knows only CoD4's own levels: we equip below
	level.campaign = "german";

	precacheItem( "mp44" );
	precacheItem( "beretta" );
	precacheItem( "fraggrenade" );
	precacheItem( "flash_grenade" );
	precacheModel( "viewhands_black_kit" );
	precacheModel( "lights_cagelight_red_on" );
	precacheModel( "lights_cagelight_wht_on" );
	precacheString( &"GER_KELLER" );
	precacheString( &"GER_L_SLIP_1" );
	precacheString( &"GER_L_SLIP_2" );
	precacheString( &"GER_PAPERS" );
	precacheString( &"GER_FILE_FOUND" );
	precacheString( &"GER_ROOM_FOUND" );
	precacheString( &"GER_L_CHALK" );
	precacheString( &"GER_L_COMMISSAR" );
	precacheString( &"GER_TALLY_KILLS" );
	precacheString( &"GER_TALLY_PAPERS" );
	precacheString( &"GER_TALLY_ROOMS" );
	precacheString( &"GER_TALLY_OF" );
	precacheString( &"GER_TALLY_MINUTES" );
	precacheString( &"GER_TALLY_ALL" );
}

// After maps\_load::main().
init_after_load()
{
	// CoD4 looks every mission up in this table when the player is hurt; for one
	// it does not know, the red edges and "get to cover" stop with a script error.
	level.early_level[ level.script ] = true;

	level.player takeAllWeapons();
	level.player giveWeapon( "beretta" );
	level.player giveWeapon( "mp44" );
	level.player giveMaxAmmo( "mp44" );
	level.player giveWeapon( "fraggrenade" );
	level.player setOffhandSecondaryClass( "flash" );
	level.player giveWeapon( "flash_grenade" );
	level.player setViewmodel( "viewhands_black_kit" );
	level.player switchToWeapon( "mp44" );

	// The Vampir: the infrared set the StG 44 really had in 1945 (ZG 1229).
	// The game's own night vision does its work.
	maps\_nightvision::main();

	// The shouts in CoD4 are English, Arabic and Russian. Silence suits our
	// side better than any of them.
	battlechatter_off( "allies" );
	battlechatter_off( "axis" );		// the level carries no voices, and a missing one is a script error
	level.objective_number = 0;
	level.kills = 0;
	level.papers = 0;
	level.papers_found = 0;
	level.rooms = 0;
	level.rooms_found = 0;
}

// A spoken line, shown as text: who, what, for how long. Lines wait for each other.
say( who, line, seconds )
{
	// A newer line takes the place of an older one, which then only waits out its
	// time: the mission that spoke it must go on either way.
	if ( !isdefined( level.lines_said ) )
		level.lines_said = 0;
	level.lines_said++;
	mine = level.lines_said;

	if ( !isdefined( level.line_who ) )
	{
		level.line_who = line_hud( 322, 1.3 );
		level.line_what = line_hud( 338, 1.5 );
	}
	level.line_who.color = ( 0.75, 0.82, 0.7 );
	level.line_who setText( who );
	level.line_what setText( line );
	level.line_who.alpha = 1;
	level.line_what.alpha = 1;
	wait( seconds );
	if ( mine != level.lines_said )
		return;
	level.line_who fadeOverTime( 0.4 );
	level.line_what fadeOverTime( 0.4 );
	level.line_who.alpha = 0;
	level.line_what.alpha = 0;
	wait( 0.5 );
}

line_hud( y, scale )
{
	hud = newHudElem();
	hud.x = 0;
	hud.y = y;
	hud.alignX = "center";
	hud.alignY = "middle";
	hud.horzAlign = "center";
	hud.vertAlign = "top";
	hud.fontScale = scale;
	hud.sort = 10;
	hud.alpha = 0;
	hud.hidewheninmenu = true;
	return hud;
}

// Finish the objective before, if any, and set the next one.
next_objective( text, place )
{
	if ( level.objective_number > 0 )
		objective_state( level.objective_number, "done" );
	level.objective_number++;
	objective_add( level.objective_number, "current", text, getent( place, "targetname" ).origin );
	objective_current( level.objective_number );
}

objectives_done()
{
	objective_state( level.objective_number, "done" );
}

// Every soldier placed under one name comes at once and makes for `goal`.
spawn_group( name, goal, radius )
{
	guys = [];
	spawners = getentarray( name, "targetname" );
	assertex( spawners.size > 0, "no spawners called " + name );
	for ( i = 0; i < spawners.size; i++ )
	{
		spawners[ i ].count = 1;
		guy = spawners[ i ] spawn_ai();
		if ( spawn_failed( guy ) )
			continue;
		if ( isdefined( goal ) )
			guy send_to( goal, radius );
		guys[ guys.size ] = guy;
		thread count_kill( guy );
	}
	for ( i = 0; i < guys.size; i++ )
	{
		if ( isSubStr( guys[ i ].classname, "commissar" ) )
			thread commissar( guys[ i ], guys, goal, radius );
	}
	return guys;
}

// The player's kills are counted for the end of the mission, and one made while he
// holds time back gives him some of it again: so it pays to go forward.
count_kill( guy )
{
	guy waittill( "death", killer );
	if ( !isdefined( killer ) || killer != level.player )
		return;
	level.kills++;
	if ( isdefined( level.slipping ) && level.slipping )
		level.slip = min( level.slip_full, level.slip + 0.8 );
}

// Shoot the commissar and his men lose heart: they fall back to where he stood when
// they came, shoot badly, and need seven seconds to come on again.
commissar( leader, men, goal, radius )
{
	back = leader.origin;
	leader waittill( "death", killer );
	if ( !isdefined( killer ) )
		return;		// taken off the map, not shot
	thread say( &"GER_KELLER", &"GER_L_COMMISSAR", 3 );
	for ( i = 0; i < men.size; i++ )
	{
		if ( !isalive( men[ i ] ) )
			continue;
		men[ i ].steady = men[ i ].baseaccuracy;
		men[ i ].baseaccuracy = men[ i ].steady * 0.3;
		men[ i ].goalradius = 160;
		men[ i ] set_goal_pos( back );
	}
	wait( 7 );
	for ( i = 0; i < men.size; i++ )
	{
		if ( !isalive( men[ i ] ) || !isdefined( men[ i ].steady ) )
			continue;
		men[ i ].baseaccuracy = men[ i ].steady;
		if ( isdefined( goal ) )
			men[ i ] send_to( goal, radius );
	}
}

spawn_one( name )
{
	guys = spawn_group( name );
	return guys[ 0 ];
}

send_to( goal, radius )
{
	self.goalradius = radius;
	self set_goal_pos( getent( goal, "targetname" ).origin );
}

send_group( guys, goal, radius )
{
	for ( i = 0; i < guys.size; i++ )
	{
		if ( isalive( guys[ i ] ) )
			guys[ i ] send_to( goal, radius );
	}
}

everyone_to( place, radius )
{
	send_group( level.squad, place, radius );
	level.officer send_to( place, radius );
}

// A wave, until no more than `left` of it stand. The stragglers are let go
// after `patience` seconds: one lost man must never stop a mission.
fight_wave( name, goal, radius, left, patience )
{
	wait_for_dead( spawn_group( name, goal, radius ), left, patience );
}

wait_for_dead( guys, left, patience )
{
	// Not waittill_dead(): it miscounts when some have fallen before the wait begins.
	end = gettime() + patience * 1000;
	while ( gettime() < end )
	{
		standing = 0;
		for ( i = 0; i < guys.size; i++ )
		{
			if ( isalive( guys[ i ] ) )
				standing++;
		}
		if ( standing <= left )
			return;
		wait( 0.25 );
	}
}

teleport_player( place )
{
	spot = getent( place, "targetname" );
	level.player setOrigin( spot.origin + ( 0, 0, 8 ) );
	level.player setPlayerAngles( spot.angles );
}

// Shells landing above: a thump, a shake, dust from the ceiling near the player.
shelling( stop )
{
	level endon( stop );
	for ( ;; )
	{
		wait( randomfloatrange( 7, 16 ) );
		strength = randomfloatrange( 0.12, 0.3 );
		thread play_sound_in_space( "elm_artillery_med", level.player.origin + ( 0, 0, 200 ) );
		earthquake( strength, 1.2, level.player.origin, 800 );
		eye = level.player geteye();
		for ( i = 0; i < 2; i++ )
		{
			above = eye + ( randomintrange( -120, 120 ), randomintrange( -60, 60 ), 0 );
			roof = physicstrace( above, above + ( 0, 0, 300 ) );
			playfx( level._effect[ "ceiling_dust" ], roof );
		}
	}
}

fade( shader, seconds, alpha )
{
	if ( !isdefined( level.fade_hud ) )
	{
		level.fade_hud = newHudElem();
		level.fade_hud.horzAlign = "fullscreen";
		level.fade_hud.vertAlign = "fullscreen";
		level.fade_hud.alpha = 0;
		level.fade_hud.sort = 5;
	}
	level.fade_hud setShader( shader, 640, 480 );
	level.fade_hud fadeOverTime( seconds );
	level.fade_hud.alpha = alpha;
	wait( seconds );
}

// How well the squad shoots. In the narrow passages it left the player nothing to do.
squad_aim( accuracy )
{
	for ( i = 0; i < level.squad.size; i++ )
		level.squad[ i ].baseaccuracy = accuracy;
	level.officer.baseaccuracy = accuracy;
}

// The Soviets on the far side of a shut gate, or a floor above, are out of the story.
leave_behind( nearest )
{
	rest = getaiarray( "axis" );
	for ( i = 0; i < rest.size; i++ )
	{
		if ( distance( rest[ i ].origin, level.player.origin ) >= nearest )
			rest[ i ] delete();
	}
}

// The lamps that hang in a cage: white with power, red without.
lamps( model )
{
	all = getentarray( "lamp", "targetname" );
	for ( i = 0; i < all.size; i++ )
	{
		if ( issubstr( all[ i ].model, "cagelight" ) )
			all[ i ] setmodel( model );
	}
}

// A clock at the top of the screen. If nobody sends `stop` in time the mission is lost,
// and `why` is the line under it.
time_left( seconds, label, stop, why )
{
	level.clock = newHudElem();
	level.clock.x = 0;
	level.clock.y = 60;
	level.clock.alignX = "center";
	level.clock.horzAlign = "center";
	level.clock.fontScale = 1.6;
	level.clock.color = ( 1, 0.5, 0.35 );
	level.clock.label = label;
	level.clock setTimer( seconds );
	thread out_of_time( seconds, stop, why );
	level waittill( stop );
	level.clock destroy();
}

out_of_time( seconds, stop, why )
{
	level endon( stop );
	wait( seconds );
	level.clock.alpha = 0;
	thread fade( "white", 0.4, 1 );
	setDvar( "ui_deadquote", why );
	level.player disableWeapons();
	missionFailedWrapper();
}

shut( gate )
{
	gate playsound( "artillery_impact" );
	gate movez( -100, 1.2, 0.6, 0 );
	gate waittill( "movedone" );
	gate disconnectpaths();
}

// -- the Bell ------------------------------------------------------------------
// Three waves while the machine charges, a third with each. This fight
// is the measure for the others: change nothing here for one mission's sake.
charge_bell( waves, goal, label )
{
	level.no_slip = true;		// the Bell keeps its own time, and this fight its balance
	level.charge = 0;
	thread bell_turns();
	charge( waves, goal, label );
}

charge( waves, goal, label )
{
	level.charge = 0;
	thread bell_meter( label );
	for ( i = 1; i <= 3; i++ )
	{
		thread charge_to( i * 33 );
		fight_wave( waves + i, goal, 450, 1, 75 );
		autosave_by_name( waves + i );
	}
	charge_to( 100 );
}

charge_to( goal )
{
	level notify( "charging" );
	level endon( "charging" );
	while ( level.charge < goal )
	{
		level.charge++;
		wait( 0.6 );
	}
}

// How far the machine is, as a line at the top of the screen.
bell_meter( label )
{
	level.meter = newHudElem();
	level.meter.x = 0;
	level.meter.y = 60;
	level.meter.alignX = "center";
	level.meter.horzAlign = "center";
	level.meter.fontScale = 1.6;
	level.meter.color = ( 0.55, 0.8, 1 );
	level.meter.label = label;
	while ( isdefined( level.meter ) )
	{
		level.meter setValue( level.charge );
		wait( 0.2 );
	}
}

// The rings turn faster as it charges, and the coils begin to throw sparks.
bell_turns()
{
	rings = [];
	for ( i = 1; i <= 3; i++ )
		rings[ rings.size ] = getent( "bell_ring" + i, "targetname" );
	coils = getentarray( "coil", "targetname" );
	for ( ;; )
	{
		turn = 40 + level.charge * 5;
		for ( i = 0; i < rings.size; i++ )
		{
			way = 1;
			if ( i == 1 )
				way = -1;
			rings[ i ] rotateyaw( turn * way, 1 );
		}
		if ( coils.size > 0 && randomint( 100 ) < level.charge )
		{
			coil = coils[ randomint( coils.size ) ];
			playfx( level._effect[ "arc" ], coil.origin + ( 0, 0, 100 ) );
		}
		wait( 1 );
	}
}

// The player walks into the machine; ends with a black screen.
enter_bell()
{
	wait( 3 );		// time to hear the line before, for one who already stands there
	use = getent( "trig_bell", "targetname" );
	use trigger_on();
	use waittill( "trigger" );
	objectives_done();
	into_the_bell();
}

into_the_bell()
{
	level.player enableInvulnerability();
	level.player freezeControls( true );
	thread play_sound_in_space( "artillery_explosion", level.player.origin );
	earthquake( 0.7, 3, level.player.origin, 1500 );
	fade( "white", 2.5, 1 );
	if ( isdefined( level.meter ) )
		level.meter destroy();
	fade( "black", 2, 1 );
}

// What the player did, on the dark screen, and then the next mission. Whoever missed
// something sees how much, and may come back for it.
mission_over( next )
{
	tally( 170, &"GER_TALLY_KILLS", level.kills );
	if ( level.papers > 0 )
		tally( 194, &"GER_TALLY_PAPERS", level.papers_found, level.papers );
	if ( level.rooms > 0 )
		tally( 218, &"GER_TALLY_ROOMS", level.rooms_found, level.rooms );
	tally( 242, &"GER_TALLY_MINUTES", int( gettime() / 60000 ) + 1 );
	if ( level.papers_found + level.rooms_found == level.papers + level.rooms )
	{
		all = line_hud( 274, 1.5 );
		all.color = ( 1, 0.85, 0.5 );
		all setText( &"GER_TALLY_ALL" );
		all.alpha = 1;
	}
	wait( 7 );
	if ( isdefined( next ) )
		changelevel( next, false );
	else
		end_campaign( level.script );
}

tally( y, label, count, total )
{
	row = line_hud( y, 1.6 );
	row.alignX = "right";
	row.x = 40;
	row.label = label;
	row setValue( count );
	row.alpha = 1;
	if ( isdefined( total ) )
	{
		row = line_hud( y, 1.6 );
		row.alignX = "left";
		row.x = 46;
		row.label = &"GER_TALLY_OF";
		row setValue( total );
		row.alpha = 1;
	}
	level.player playLocalSound( "ger_radio_click" );
	wait( 0.6 );
}

// CoD4's own end screen without a "next mission", as its last mission does it.
end_campaign( mission )
{
	setsaveddvar( "ui_nextMission", "0" );
	missionSuccess( mission, false );
}

// -- radios -----------------------------------------------------------------------
// A set placed with radio() in the map plays `sound` (soundaliases/ger.csv) until
// somebody switches it off, and from the beginning when it is switched on again.
radio_on( name, sound )
{
	set = getent( name, "targetname" );
	set thread radio_switch( getent( "trig_" + name, "targetname" ), sound );
}

radio_switch( use, sound )
{
	self endon( "no_power" );
	for ( ;; )
	{
		self playLoopSound( sound );
		use waittill( "trigger" );
		self stopLoopSound();
		self playSound( "ger_radio_click" );
		use waittill( "trigger" );
		self playSound( "ger_radio_click" );
	}
}

radio_dead( name )
{
	set = getent( name, "targetname" );
	set notify( "no_power" );
	set stopLoopSound();
	getent( "trig_" + name, "targetname" ) trigger_off();
}

// -- the time slip ------------------------------------------------------------------
// From mission 2 on: since the Bell, Keller can hold time back for `seconds`, and
// has all of it again 15 seconds after he used it up, two sooner for each hidden room
// he has found. Not while a Bell is running.
// The key (X, src/ger_keys.cfg) sets ger_slip: notifyOnCommand never hears an empty
// action slot, and every other command already means something.
time_slip( seconds )
{
	setTimeScale( 1 );
	setDvar( "ger_files_" + level.script, "0" );
	level.slip_refill = 15;
	missions = strtok( "ger_bunker ger_eule ger_nordlicht ger_base211 ger_tunguska ger_nachtlicht", " " );
	for ( i = 0; i < missions.size; i++ )
	{
		seconds += getDvarInt( "ger_files_" + missions[ i ] );
		level.slip_refill -= 2 * getDvarInt( "ger_room_" + missions[ i ] );
	}
	show_chalk( false );
	level.slip_full = seconds;
	level.slip = seconds;
	level.slipping = false;
	setDvar( "ger_slip", "0" );
	thread slip_bar();
	thread slip_clock();
	for ( ;; )
	{
		wait( 0.05 );
		if ( getDvarInt( "ger_slip" ) == 0 )
			continue;
		setDvar( "ger_slip", "0" );
		if ( level.slipping )
			slip_end();
		else if ( level.slip > 0.5 && !isdefined( level.no_slip ) )
			slip_begin();
	}
}

slip_begin()
{
	level.slipping = true;
	level.player playLocalSound( "ger_slip_in" );
	visionSetNaked( "ger_slip", 0.1 );
	level.player setMoveSpeedScale( 1.6 );		// he is held back less than the others
	setTimeScale( 0.35 );
	show_chalk( true );
}

slip_end()
{
	level.slipping = false;
	setTimeScale( 1 );
	level.player setMoveSpeedScale( 1 );
	show_chalk( false );
	visionSetNaked( "default", 0.4 );
	level.player playLocalSound( "ger_slip_out" );
}

slip_clock()
{
	for ( ;; )
	{
		wait( 0.05 );
		if ( !level.slipping )
			level.slip = min( level.slip_full, level.slip + level.slip_full * 0.05 / level.slip_refill );
		else
		{
			level.slip -= 0.05 / 0.35;		// a wait is slowed down as well: count the player's seconds
			if ( level.slip <= 0 || isdefined( level.no_slip ) || !isalive( level.player ) )
				slip_end();
		}
	}
}

slip_bar()
{
	bar = newHudElem();
	bar.alignX = "center";
	bar.horzAlign = "center";
	bar.x = 0;
	bar.y = 420;		// just above the compass
	bar.color = ( 0.55, 0.8, 1 );
	for ( ;; )
	{
		bar setShader( "white", int( 1 + 119 * max( level.slip, 0 ) / level.slip_full ), 4 );
		if ( level.slip < level.slip_full )
			bar.alpha = 0.75;
		else
			bar.alpha = 0;
		wait( 0.05 );
	}
}

// Papers for those who look round. Each tells more of the story and lets Keller
// hold time a second longer, in this mission and the later ones.
hidden_file( number, line )
{
	level.papers++;
	setDvar( "ger_files_" + level.script, "0" );
	use = getent( "trig_file_" + number, "targetname" );
	use waittill( "trigger" );
	use trigger_off();
	level.player playLocalSound( "ger_radio_click" );
	found = "ger_files_" + level.script;
	setDvar( found, getDvarInt( found ) + 1 );
	level.papers_found++;
	if ( isdefined( level.slip ) )		// in Berlin he cannot do it yet
	{
		level.slip_full++;
		level.slip = level.slip_full;
		thread found( &"GER_FILE_FOUND" );
	}
	say( &"GER_PAPERS", line, 9 );
}

found( text )
{
	if ( isdefined( level.note ) )
		level.note destroy();		// two at once cannot be read
	note = line_hud( 402, 1.3 );
	level.note = note;
	note.color = ( 0.55, 0.8, 1 );
	note setText( text );
	note.alpha = 1;
	wait( 6 );
	if ( isdefined( note ) )
		note destroy();
}

// -- hidden rooms ---------------------------------------------------------------------
// One in each mission, behind a wall that gives way (hidden_room() in the map). Every one
// has a clue. In Berlin it is music where no music should be; later it is a chalk K that
// is only there while time is held back (chalk() in the map). Who draws it comes out at
// the end: Keller himself, on his way round.
hidden_room( line )
{
	level.rooms++;
	setDvar( "ger_room_" + level.script, "0" );
	use = getent( "trig_hidden", "targetname" );
	panel = getent( "hidden_panel", "targetname" );
	use waittill( "trigger" );
	use trigger_off();
	level.rooms_found++;
	setDvar( "ger_room_" + level.script, "1" );
	marks = getentarray( "chalk", "targetname" );
	for ( i = 0; i < marks.size; i++ )
	{
		if ( distance( marks[ i ].origin, use getOrigin() ) < 80 )
			marks[ i ] delete();
	}
	panel playSound( "artillery_impact" );
	earthquake( 0.2, 2, panel.origin, 600 );
	panel movez( -100, 3, 0.8, 0.4 );
	if ( isdefined( level.slip ) )
	{
		level.slip_refill -= 2;
		thread found( &"GER_ROOM_FOUND" );
	}
	panel waittill( "movedone" );
	say( &"GER_KELLER", line, 7 );
}

show_chalk( seen )
{
	marks = getentarray( "chalk", "targetname" );
	for ( i = 0; i < marks.size; i++ )
	{
		if ( !seen )
		{
			marks[ i ] hide();
			continue;
		}
		marks[ i ] show();
		if ( getDvarInt( "ger_chalk_known" ) == 0 && distance( marks[ i ].origin, level.player.origin ) < 450 )
		{
			setDvar( "ger_chalk_known", "1" );		// he wonders about it once
			thread say( &"GER_KELLER", &"GER_L_CHALK", 6 );
		}
	}
}

// -- the Blitzgewehr -----------------------------------------------------------------
// weapons/sp/ger_blitz (tools/prototypes.py). Its shot is an ordinary bullet; the
// lightning that jumps on from where it lands, from man to man, is made here.
blitzgewehr()
{
	for ( ;; )
	{
		level.player waittill( "weapon_fired" );
		if ( level.player getCurrentWeapon() == "ger_blitz" )
			thread blitz_shot();
	}
}

blitz_shot()
{
	angles = level.player getPlayerAngles();
	ahead = anglesToForward( angles );
	eye = level.player getEye();
	hit = bulletTrace( eye, eye + vector_multiply( ahead, 4000 ), true, level.player );
	at = hit[ "position" ];
	muzzle = eye + vector_multiply( ahead, 40 ) + vector_multiply( anglesToRight( angles ), 7 ) - ( 0, 0, 7 );
	blitz_bolt( muzzle, at );
	playFx( level._effect[ "arc" ], at );

	struck = [];
	for ( jump = 0; jump < 3; jump++ )
	{
		guy = blitz_next( at, struck );
		if ( !isdefined( guy ) )
			return;
		struck[ struck.size ] = guy;
		to = guy.origin + ( 0, 0, 44 );
		blitz_bolt( at, to );
		playFx( level._effect[ "arc" ], to );
		thread play_sound_in_space( "ger_blitz_hit", to );
		guy doDamage( guy.health + 200, at, level.player );
		at = to;
		wait( 0.1 );
	}
}

// The nearest living Soviet within reach whom the lightning has not had yet.
blitz_next( at, struck )
{
	best = undefined;
	reach = 220;
	guys = getAiArray( "axis" );
	for ( i = 0; i < guys.size; i++ )
	{
		known = false;
		for ( k = 0; k < struck.size; k++ )
		{
			if ( struck[ k ] == guys[ i ] )
				known = true;
		}
		away = distance( guys[ i ].origin + ( 0, 0, 44 ), at );
		if ( known || away > reach || !isalive( guys[ i ] ) )
			continue;
		best = guys[ i ];
		reach = away;
	}
	return best;
}

// A crooked line of short flashes between two places.
blitz_bolt( from, to )
{
	way = to - from;
	steps = int( distance( from, to ) / 14 );
	if ( steps > 60 )
		steps = 60;
	if ( steps < 1 )
		return;
	off = ( 0, 0, 0 );
	for ( i = 1; i <= steps; i++ )
	{
		// It wanders off its way and is drawn back, so that the shooter sees it too.
		off = vector_multiply( off, 0.8 ) + ( randomFloatRange( -11, 11 ), randomFloatRange( -11, 11 ), randomFloatRange( -11, 11 ) );
		playFx( level._effect[ "bolt" ], from + vector_multiply( way, i / steps ) + off );
	}
}
