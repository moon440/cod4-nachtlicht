// SPDX-License-Identifier: GPL-3.0-or-later
// Mission 5: Tunguska, October 1929. Keller is alone, with a pistol and a knife, in a night
// outpost of the men who dig out the other machine. This one's own
// game is light: lamps can be shot out, and that draws a guard. Being caught is not the end:
// they can lose him (hunt() in _ger_sneak.gsc), and every part begins quietly, with a save.

#include maps\_utility;
#include common_scripts\utility;
#include maps\_ger;
#include maps\_ger_sneak;

main()
{
	level._effect[ "spark" ] = loadfx( "explosions/sparks_a" );
	level._effect[ "arc" ] = loadfx( "explosions/powerlines_a" );
	level._effect[ "snow" ] = loadfx( "weather/snow_light" );
	level._effect[ "fire" ] = loadfx( "fire/firelp_med_pm" );
	precacheModel( "lights_cagelight_red_off" );
	precacheShader( "black" );
	precacheShader( "white" );
	precache_text();

	init_before_load();
	sneak_precache();
	default_start( ::start_forest );
	add_start( "outpost", ::start_outpost, &"GER_TUNGUSKA_START_OUTPOST" );
	add_start( "shaft", ::start_shaft, &"GER_TUNGUSKA_START_SHAFT" );
	add_start( "pit", ::start_pit, &"GER_TUNGUSKA_START_PIT" );
	maps\_load::main();
	init_after_load();

	sneak_anims();
	level.squad = [];
	setExpFog( 500, 3600, 0.03, 0.045, 0.08, 0 );
	level.player takeWeapon( "mp44" );
	getent( "trig_log", "targetname" ) trigger_off();
	getent( "trig_ring", "targetname" ) trigger_off();
	fire = spawnFx( level._effect[ "fire" ], getent( "outpost_fire", "targetname" ).origin - ( 0, 0, 28 ) );
	triggerFx( fire );
	// Alone, with a pistol: at CoD4's own strength one guard kills him in a second, with two
	// blows of the rifle butt (81 of 100 each). Bullets count half here, blows a third.
	setSavedDvar( "player_damageMultiplier", getDvarFloat( "player_damageMultiplier" ) * 0.5 );
	setSavedDvar( "player_meleeDamageMultiplier", getDvarFloat( "player_meleeDamageMultiplier" ) * 0.35 );
	anim.player_attacker_accuracy *= 0.4;
	level.player.attackerAccuracy = anim.player_attacker_accuracy;
	thread light_and_dark();
	thread snowfall();
	thread time_slip( 5 );
	thread hidden_file( 1, &"GER_TUNGUSKA_L_FILE_1" );
	thread hidden_file( 2, &"GER_TUNGUSKA_L_FILE_2" );
	thread hidden_room( &"GER_TUNGUSKA_L_ROOM" );
}

// Every text a HUD element shows has to be known before the level starts.
precache_text()
{
	precacheString( &"GER_TUNGUSKA_INTRO_TITLE" );
	precacheString( &"GER_TUNGUSKA_INTRO_PLACE" );
	precacheString( &"GER_TUNGUSKA_INTRO_WHO" );
	precacheString( &"GER_TUNGUSKA_LIGHT" );
	precacheString( &"GER_TUNGUSKA_COMMANDER" );
	precacheString( &"GER_TUNGUSKA_L_WAKE_1" );
	precacheString( &"GER_TUNGUSKA_L_WAKE_2" );
	precacheString( &"GER_TUNGUSKA_L_DARK" );
	precacheString( &"GER_TUNGUSKA_L_OUTPOST" );
	precacheString( &"GER_TUNGUSKA_L_LOG_1" );
	precacheString( &"GER_TUNGUSKA_L_LOG_2" );
	precacheString( &"GER_TUNGUSKA_L_ALARM" );
	precacheString( &"GER_TUNGUSKA_L_PIT" );
	precacheString( &"GER_TUNGUSKA_L_COM_1" );
	precacheString( &"GER_TUNGUSKA_L_COM_2" );
	precacheString( &"GER_TUNGUSKA_L_END_1" );
	precacheString( &"GER_TUNGUSKA_L_END_2" );
	precacheString( &"GER_TUNGUSKA_L_FILE_1" );
	precacheString( &"GER_TUNGUSKA_L_FILE_2" );
	precacheString( &"GER_TUNGUSKA_L_ROOM" );
}

start_forest()	{ thread play_from( 1 ); }
start_outpost()	{ teleport_player( "start_outpost" );	thread play_from( 2 ); }
start_shaft()	{ teleport_player( "start_shaft" );	thread play_from( 3 ); }
start_pit()		{ teleport_player( "start_pit" );	thread play_from( 4 ); }

play_from( part )
{
	wait( 0.1 );		// the soldiers' scripts are ready one frame after _load
	give_quiet_pistol();
	if ( part <= 2 )
	{
		sneak_begin();
		guards( "forest_guard" );
		guards( "outpost_guard" );
		thread hunted( ( 0, 0, 200 ) );
	}
	if ( part <= 1 )
		forest();
	if ( part <= 2 )
		outpost();
	if ( part <= 3 )
		shaft();
	pit();
}

snowfall()
{
	for ( ;; )
	{
		at = level.player.origin;
		if ( at[ 0 ] < 1480 || at[ 0 ] > 2076 )
			playfx( level._effect[ "snow" ], at + ( 0, 0, 300 ), at + ( 0, 0, 350 ) );
		wait( 0.1 );
	}
}

// -- 1: the forest that fell -------------------------------------------------------------
forest()
{
	fade( "white", 0.05, 1 );
	lines = [];
	lines[ lines.size ] = &"GER_TUNGUSKA_INTRO_TITLE";
	lines[ lines.size ] = &"GER_TUNGUSKA_INTRO_PLACE";
	lines[ lines.size ] = &"GER_TUNGUSKA_INTRO_WHO";
	thread maps\_introscreen::introscreen_feed_lines( lines );
	thread fade( "white", 4, 0 );
	next_objective( &"GER_TUNGUSKA_OBJ_OUTPOST", "obj_outpost" );
	thread forest_lines();
	trigger_wait_targetname( "trig_outpost" );
	they_forget();
	for ( i = 0; i < level.guards.size; i++ )
	{
		if ( isalive( level.guards[ i ] ) && level.guards[ i ].origin[ 0 ] < -906 )		// outside the palisade
			level.guards[ i ] delete();
	}
	wait( 0.5 );		// the hunt is over by then
	quiet_save( "outpost" );
}

forest_lines()
{
	say( &"GER_KELLER", &"GER_TUNGUSKA_L_WAKE_1", 6 );
	say( &"GER_KELLER", &"GER_TUNGUSKA_L_WAKE_2", 6 );
	quiet_save( "forest" );
	thread found( &"GER_TUNGUSKA_LIGHT" );
	say( &"GER_KELLER", &"GER_TUNGUSKA_L_DARK", 6 );
}

hunted( siren )
{
	level endon( "sneak_over" );
	level waittill( "hunt" );
	thread play_sound_in_space( "ger_siren", siren );
	if ( isdefined( level.warned ) )
		return;
	level.warned = true;
	thread say( &"GER_KELLER", &"GER_TUNGUSKA_L_ALARM", 5 );
}

// -- 2: the commander's hut ------------------------------------------------------------------
outpost()
{
	next_objective( &"GER_TUNGUSKA_OBJ_LOG", "obj_log" );
	thread say( &"GER_KELLER", &"GER_TUNGUSKA_L_OUTPOST", 6 );
	use = getent( "trig_log", "targetname" );
	use trigger_on();
	use waittill( "trigger" );
	use trigger_off();
	level.player playLocalSound( "ger_radio_click" );
	thread log_lines();
	quiet_save( "log" );
}

log_lines()
{
	say( &"GER_KELLER", &"GER_TUNGUSKA_L_LOG_1", 6 );
	say( &"GER_KELLER", &"GER_TUNGUSKA_L_LOG_2", 6 );
}

// -- 3: down -------------------------------------------------------------------------------------
shaft()
{
	next_objective( &"GER_TUNGUSKA_OBJ_PIT", "obj_pit" );
	trigger_wait_targetname( "trig_shaft" );
	sneak_end();
	leave_behind( 0 );
	autosave_by_name( "shaft" );
}

// -- 4: the pit -----------------------------------------------------------------------------------
// Nobody down here has heard anything.
pit()
{
	next_objective( &"GER_TUNGUSKA_OBJ_RING", "obj_ring" );
	sneak_begin();
	guards( "pit_guard" );
	thread hunted( ( 2700, 0, -100 ) );
	thread bell_turns_alone();
	trigger_wait_targetname( "trig_ledge" );
	quiet_save( "pit" );
	thread say( &"GER_KELLER", &"GER_TUNGUSKA_L_PIT", 5 );
	use = getent( "trig_ring", "targetname" );
	use trigger_on();
	use waittill( "trigger" );
	use trigger_off();
	level.no_slip = true;
	sneak_end();
	level notify( "ring_taken" );
	level.player enableInvulnerability();
	level.player playLocalSound( "ger_blitz_hit" );
	getent( "bell_ring1", "targetname" ) hide();
	the_commander();
	mission_ends();
}

bell_turns_alone()
{
	level endon( "ring_taken" );
	for ( ;; )
	{
		for ( i = 1; i <= 3; i++ )
			getent( "bell_ring" + i, "targetname" ) rotateyaw( 100 - 200 * ( i % 2 ), 2 );
		if ( randomint( 4 ) == 0 )
			playfx( level._effect[ "arc" ], getent( "bell_top", "targetname" ).origin + ( 0, 0, 150 ) );
		wait( 2 );
	}
}

// He has known all along. He stands on the other side of the machine and lets it happen.
the_commander()
{
	objectives_done();
	men = getaiarray( "axis" );
	for ( i = 0; i < men.size; i++ )
	{
		men[ i ] notify( "end_patrol" );
		men[ i ].ignoreall = true;
		men[ i ] clearEnemy();
	}
	him = spawn_one( "commander" );
	him thread magic_bullet_shield();
	him.ignoreall = true;
	him.goalradius = 16;
	him setGoalPos( him.origin );
	say( &"GER_TUNGUSKA_COMMANDER", &"GER_TUNGUSKA_L_COM_1", 6 );
	say( &"GER_TUNGUSKA_COMMANDER", &"GER_TUNGUSKA_L_COM_2", 6 );
}

mission_ends()
{
	into_the_bell();
	say( &"GER_KELLER", &"GER_TUNGUSKA_L_END_1", 6 );
	say( &"GER_KELLER", &"GER_TUNGUSKA_L_END_2", 7 );
	mission_over( "ger_nachtlicht" );
}
