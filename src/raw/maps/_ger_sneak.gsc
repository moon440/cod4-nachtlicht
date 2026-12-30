// SPDX-License-Identifier: GPL-3.0-or-later
// Guards who do not know that the player is there.
//
// A mission calls sneak_begin(), then guards( "name" ) for each group placed in the map.
// They walk their rounds, and each counts for himself how sure he is of the player: fast
// when he stands close by, slowly when he crouches far off, not at all behind a wall or
// a man's back. The bar at the top shows the surest of them.
// "alarm" is sent when one is certain, or lives two seconds after finding a body, or
// hears a shot that is not the quiet pistol's. From then on all of them fight.
// sneak_end() stops it; wake_guards() then makes ordinary enemies of those who are left.
// light_and_dark() is for a mission at night: see there. In such a mission being seen is not
// the end: the nearest guards hunt him, and he can lose them again (hunt()).

#include maps\_utility;
#include common_scripts\utility;
#include maps\_ger;

#using_animtree( "generic_human" );

// Before maps\_load::main().
sneak_precache()
{
	precacheItem( "ger_quiet" );
	precacheString( &"GER_SEEN_BAR" );
	precacheString( &"GER_SEEN_HUNT" );
	precacheString( &"GER_SEEN_LOST" );
}

// The names maps\_patrol asks for. No telephones: idle 3 and 5 are other ones here.
sneak_anims()
{
	level.scr_anim[ "generic" ][ "patrol_walk" ] = %patrol_bored_patrolwalk;
	level.scr_anim[ "generic" ][ "patrol_walk_twitch" ] = %patrol_bored_patrolwalk_twitch;
	level.scr_anim[ "generic" ][ "patrol_stop" ] = %patrol_bored_walk_2_bored;
	level.scr_anim[ "generic" ][ "patrol_start" ] = %patrol_bored_2_walk;
	level.scr_anim[ "generic" ][ "patrol_turn180" ] = %patrol_bored_2_walk_180turn;
	level.scr_anim[ "generic" ][ "patrol_idle_1" ] = %patrol_bored_idle;
	level.scr_anim[ "generic" ][ "patrol_idle_2" ] = %patrol_bored_idle_smoke;
	level.scr_anim[ "generic" ][ "patrol_idle_3" ] = %patrol_bored_twitch_stretch;
	level.scr_anim[ "generic" ][ "patrol_idle_4" ] = %patrol_bored_twitch_bug;
	level.scr_anim[ "generic" ][ "patrol_idle_5" ] = %patrol_bored_idle;
	level.scr_anim[ "generic" ][ "patrol_idle_smoke" ] = %patrol_bored_idle_smoke;
	level.scr_anim[ "generic" ][ "patrol_idle_stretch" ] = %patrol_bored_twitch_stretch;
}

give_quiet_pistol()
{
	level.player takeWeapon( "beretta" );
	level.player giveWeapon( "ger_quiet" );
	level.player giveMaxAmmo( "ger_quiet" );
	level.player switchToWeapon( "ger_quiet" );
}

sneak_begin()
{
	level notify( "sneak_over" );
	level.alarmed = false;
	if ( isdefined( level.hunting ) )
		level.hunting = false;
	level.fallen = [];
	level.guards = [];
	thread remember_alarm();
	thread loud_shots();
	thread grenades();
	thread seen_bar();
}

sneak_end()
{
	level notify( "sneak_over" );
}

remember_alarm()
{
	level endon( "sneak_over" );
	level waittill( "alarm" );
	level.alarmed = true;
}

// One group. script_noteworthy in the map names the first point of a man's round; one
// without it stays where he is and looks the way he was placed.
guards( name )
{
	men = spawn_group( name );
	for ( i = 0; i < men.size; i++ )
	{
		level.guards[ level.guards.size ] = men[ i ];
		if ( !level.alarmed )
			men[ i ] thread guard();
	}
}

guard()
{
	self endon( "death" );
	level endon( "sneak_over" );
	self.ignoreall = true;
	self.sure = 0;
	self.home = self.origin;
	self.facing = self.angles[ 1 ];
	self thread falls();
	self thread hurt();
	self thread watches();
	// On open ground he has seen the player in the frame he appeared in, and _patrol gives up
	// on a man with an enemy: he then ran for cover instead of walking his round.
	self clearEnemy();
	while ( isdefined( self.enemy ) )
		wait( 0.05 );
	if ( isdefined( self.script_noteworthy ) )
		self thread maps\_patrol::patrol( self.script_noteworthy );
	else
	{
		self.goalradius = 16;
		self setGoalPos( self.origin );
	}
	level waittill( "alarm" );
	wait( randomfloat( 0.6 ) );
	self wakes();
}

wake_guards()
{
	for ( i = 0; i < level.guards.size; i++ )
	{
		if ( isalive( level.guards[ i ] ) )
			level.guards[ i ] wakes();
	}
}

wakes()
{
	self notify( "end_patrol" );
	self stopAnimScripted();
	self clear_run_anim();
	self allowedStances( "stand", "crouch", "prone" );
	self.disableArrivals = false;
	self.disableExits = false;
	self.ignoreall = false;
	self.goalradius = 500;
	self setGoalPos( level.player.origin );
}

falls()
{
	self waittill( "death" );
	if ( isdefined( self ) )		// not one who was taken off the map
		level.fallen[ level.fallen.size ] = self.origin;
}

hurt()
{
	self endon( "death" );
	level endon( "alarm" );
	level endon( "sneak_over" );
	for ( ;; )
	{
		self waittill( "damage" );
		wait( 1.2 );		// time for a second shot
		self raise_alarm( level.player.origin );
	}
}

watches()
{
	self endon( "death" );
	level endon( "alarm" );
	level endon( "sneak_over" );
	for ( ;; )
	{
		wait( 0.1 );
		if ( isdefined( self.hunts ) )
			continue;
		clear = self how_clear();
		if ( isdefined( level.hunting ) )
			clear *= 0.6;		// he is alone, and there are many of them
		if ( clear > 0 )
			self.sure += clear * 0.1;
		else
			self.sure = max( 0, self.sure - 0.05 );
		if ( self.sure >= 1 )
			self raise_alarm( level.player.origin );
		body = self sees_body();
		if ( isdefined( body ) )
		{
			self.sure = 0.99;
			wait( 2 );
			self raise_alarm( body );
		}
	}
}

// How much surer of the player he grows in a second.
how_clear()
{
	eye = self geteye();
	his = level.player geteye();
	reach = 900;
	stance = level.player getStance();
	if ( stance == "crouch" )
		reach = 480;
	if ( stance == "prone" )
		reach = 220;
	if ( isdefined( level.lit ) && !level.lit )
		reach *= 0.5;
	far = distance( eye, his );
	if ( far > reach )
		return 0;
	if ( !self faces( his ) )
	{
		// Behind his back only running is heard, and only close by.
		if ( far < 140 && length( level.player getVelocity() ) > 150 )
			return 1.5;
		return 0;
	}
	if ( !sightTracePassed( eye, his, false, self ) )
		return 0;
	return 0.15 + 1.4 * ( 1 - far / reach );
}

faces( spot )
{
	return vectordot( anglestoforward( self.angles ), vectornormalize( spot - self geteye() ) ) > 0.6;
}

// The place of a dead man he sees. Each one is found only once.
sees_body()
{
	for ( i = 0; i < level.fallen.size; i++ )
	{
		spot = level.fallen[ i ] + ( 0, 0, 14 );
		if ( distance( self.origin, spot ) < 450 && self faces( spot ) && sightTracePassed( self geteye(), spot, false, self ) )
		{
			level.fallen[ i ] = ( 0, 0, -9999 );
			return spot;
		}
	}
	return undefined;
}

loud_shots()
{
	level endon( "alarm" );
	level endon( "sneak_over" );
	for ( ;; )
	{
		level.player waittill( "weapon_fired" );
		if ( level.player getCurrentWeapon() == "ger_quiet" )
			continue;
		wait( 0.2 );
		raise_alarm( level.player.origin );
	}
}

grenades()
{
	level endon( "alarm" );
	level endon( "sneak_over" );
	for ( ;; )
	{
		level.player waittill( "grenade_fire" );
		wait( 4 );
		raise_alarm( level.player.origin );
	}
}

seen_bar()
{
	bar = newHudElem();
	bar.alignX = "center";
	bar.horzAlign = "center";
	bar.x = 0;
	bar.y = 84;
	bar.alpha = 0;
	bar thread bar_goes();
	level endon( "alarm" );
	level endon( "sneak_over" );
	for ( ;; )
	{
		most = 0;
		for ( i = 0; i < level.guards.size; i++ )
		{
			if ( isalive( level.guards[ i ] ) && isdefined( level.guards[ i ].sure ) )
				most = max( most, level.guards[ i ].sure );
		}
		most = min( most, 1 );
		if ( isdefined( level.hunting ) && level.hunting )
			most = max( 0, 1 - level.unseen / 10 );
		bar setShader( "white", int( 1 + 159 * most ), 5 );
		bar.color = ( 1, 1 - most, 1 - most );
		if ( isdefined( level.hunting ) && level.hunting )
			bar.color = ( 1, 0, 0 );
		bar.alpha = min( 1, most * 4 );
		wait( 0.05 );
	}
}

bar_goes()
{
	level waittill_either( "alarm", "sneak_over" );
	self destroy();
}

// -- light and dark --------------------------------------------------------------------
// Called once by a mission at night. In the map: "lamp_glass", a trigger_damage round each
// bulb, whose target is the lamp's model, whose target is its light; and "outpost_fire", a
// place that shines and cannot be shot out. Where nothing shines on the player the guards
// see half as far. The small square under the bar tells him which it is.
light_and_dark()
{
	level.lit = true;
	level.hunting = false;
	level.shining = getentarray( "outpost_fire", "targetname" );
	glass = getentarray( "lamp_glass", "targetname" );
	for ( i = 0; i < glass.size; i++ )
	{
		lamp = getent( glass[ i ].target, "targetname" );
		level.shining[ level.shining.size ] = lamp;
		glass[ i ] thread lamp_shot( lamp );
	}
	thread player_lit();
}

player_lit()
{
	sign = newHudElem();
	sign.alignX = "center";
	sign.horzAlign = "center";
	sign.x = 0;
	sign.y = 94;
	sign setShader( "white", 9, 9 );
	for ( ;; )
	{
		eye = level.player geteye();
		lit = false;
		for ( i = 0; i < level.shining.size; i++ )
		{
			from = level.shining[ i ].origin - ( 0, 0, 16 );
			if ( !isdefined( level.shining[ i ].out ) && distance( from, eye ) < 270 && sightTracePassed( from, eye, false, level.shining[ i ] ) )
				lit = true;
		}
		level.lit = lit;
		if ( lit )
			sign.color = ( 1, 0.85, 0.5 );
		else
			sign.color = ( 0.2, 0.32, 0.75 );
		sign.alpha = 0.9;
		wait( 0.1 );
	}
}

lamp_shot( lamp )
{
	self waittill( "trigger" );
	self trigger_off();
	lamp.out = true;
	lamp setModel( "lights_cagelight_red_off" );
	getent( lamp.target, "targetname" ) setLightIntensity( 0 );
	playFx( level._effect[ "spark" ], lamp.origin );
	thread play_sound_in_space( "ger_radio_click", lamp.origin );
	if ( !isdefined( level.guards ) || level.alarmed )
		return;
	near = undefined;
	for ( i = 0; i < level.guards.size; i++ )
	{
		man = level.guards[ i ];
		if ( !isalive( man ) || isdefined( man.looking ) || isdefined( man.hunts ) || distance( man.origin, lamp.origin ) > 800 )
			continue;
		if ( !isdefined( near ) || distance( man.origin, lamp.origin ) < distance( near.origin, lamp.origin ) )
			near = man;
	}
	if ( isdefined( near ) )
		near thread goes_to_look( lamp.origin );
}

// He leaves his place or his round, stands under the dead lamp for a while, and goes back.
goes_to_look( spot )
{
	self endon( "death" );
	self endon( "hunts" );
	level endon( "alarm" );
	level endon( "sneak_over" );
	self.looking = true;
	self notify( "end_patrol" );
	if ( isdefined( self.last_patrol_goal ) )
		self.last_patrol_goal.patrol_claimed = undefined;
	self stopAnimScripted();
	self.disableArrivals = true;
	self.disableExits = true;
	self set_generic_run_anim( "patrol_walk", true );
	wait( 0.8 );
	spot = ( spot[ 0 ], spot[ 1 ], self.origin[ 2 ] );
	spot += vectorNormalize( self.origin - spot ) * 50;		// no man fits where the post stands
	self.goalradius = 40;
	self setGoalPos( spot );
	for ( i = 0; i < 60 && distance( self.origin, spot ) > 80; i++ )		// "goal" still comes for the old one
		wait( 0.25 );
	wait( 6 );
	self.looking = undefined;
	self back_to_round();
}

back_to_round()
{
	self.ignoreall = true;
	self.sure = 0;
	self clearEnemy();
	while ( isdefined( self.enemy ) )
		wait( 0.05 );
	if ( isdefined( self.script_noteworthy ) )
	{
		self thread maps\_patrol::patrol( self.script_noteworthy );
		return;
	}
	self.disableArrivals = true;
	self.disableExits = true;
	self set_generic_run_anim( "patrol_walk", true );
	self.goalradius = 16;
	self setGoalPos( self.home );
	for ( i = 0; i < 120 && distance( self.origin, self.home ) > 40; i++ )
		wait( 0.25 );
	self orientMode( "face angle", self.facing );
}

// -- the hunt ---------------------------------------------------------------------------
// Being caught must be survivable, or nobody finishes. So at most four hunt at a time, the
// others walk on, and a hunter shoots only at what he sees: in the dark that is not far.
// Else he runs to where he was seen last. After ten seconds unseen they give up.
raise_alarm( spot )
{
	if ( !isdefined( level.hunting ) )
	{
		level notify( "alarm" );
		return;
	}
	self.sure = 0;
	level.last_seen = spot;
	level.unseen = 0;
	if ( !level.hunting )
		thread hunt();
}

hunt()
{
	level endon( "sneak_over" );
	level.hunting = true;
	level notify( "hunt" );
	thread found( &"GER_SEEN_HUNT" );
	for ( ;; )
	{
		hunters = 0;
		near = undefined;
		for ( i = 0; i < level.guards.size; i++ )
		{
			man = level.guards[ i ];
			if ( !isalive( man ) )
				continue;
			if ( isdefined( man.hunts ) )
				hunters++;
			else if ( distance( man.origin, level.last_seen ) < 900 && ( !isdefined( near ) || distance( man.origin, level.last_seen ) < distance( near.origin, level.last_seen ) ) )
				near = man;
		}
		// Who falls is replaced only while they know where he is.
		if ( hunters < 4 && isdefined( near ) && level.unseen < 1 )
			near thread hunts();
		else if ( hunters == 0 || level.unseen >= 10 )
			break;
		wait( 0.25 );
		level.unseen += 0.25;
	}
	level.hunting = false;
	thread found( &"GER_SEEN_LOST" );
	autosave_by_name( "lost" );
}

hunts()
{
	self endon( "death" );
	level endon( "sneak_over" );
	self.hunts = true;
	self.looking = undefined;
	self notify( "hunts" );
	self wakes();
	self.baseaccuracy = 0.4;
	self.ignoreall = true;		// a second of surprise: time to jump behind something
	wait( 1 );
	while ( level.hunting )
	{
		if ( self sees_prey() )
		{
			level.last_seen = level.player.origin;
			level.unseen = 0;
			self.ignoreall = false;
			self.goalradius = 350;
			self setGoalPos( level.last_seen );
			wait( 1 );
			continue;
		}
		self.ignoreall = true;
		self clearEnemy();
		self.goalradius = 120;
		self setGoalPos( level.last_seen );
		wait( 0.25 );
	}
	self.hunts = undefined;
	self back_to_round();
}

sees_prey()
{
	eye = self geteye();
	his = level.player geteye();
	reach = 1100;
	if ( !level.lit )
	{
		reach = 420;
		if ( level.player getStance() != "stand" )
			reach = 200;
	}
	far = distance( eye, his );
	return far < reach && ( far < 90 || self faces( his ) ) && sightTracePassed( eye, his, false, self );
}

// Where a new part of the mission begins, nobody comes after him from the last one.
they_forget()
{
	level.unseen = 99;
}

// Never a save in the middle of a hunt: hunt() makes one when they have lost him.
quiet_save( name )
{
	if ( !level.hunting )
		autosave_by_name( name );
}
