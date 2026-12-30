// SPDX-License-Identifier: GPL-3.0-or-later
// Test only, never part of the campaign. sp_tool.exe has no table lookups, which
// CoD4's _intelligence.gsc (the hidden laptops) needs, so this stands in for it.
// _load.gsc calls it in every level, which makes it a good place for the pilot:
// with +set pilot 1 it plays ger_bunker by itself, from objective to objective,
// and says in the log how each one went. tools/pilot.sh runs it.

#include maps\_utility;

main()
{
	if ( getdvar( "pilot" ) == "1" )
		thread pilot();
	if ( getdvar( "pilot" ) == "walk" )
		thread walk();
	if ( getdvar( "pilot" ) == "stair" )
		thread stair();
}

// One of our men walks to every place the mission sends him; paths that do not
// connect show up here in half a minute.
walk()
{
	wait( 5 );
	settimescale( getdvarfloat( "pilot_speed" ) );
	level.panel movez( -98, 0.1 );
	level.panel waittill( "movedone" );
	level.panel connectpaths();
	guy = level.squad[ 0 ];
	guy thread maps\_utility::magic_bullet_shield();
	places = [];
	places[ 0 ] = "obj_conference";
	places[ 1 ] = "squad_garden";
	places[ 2 ] = "squad_lounge";
	places[ 3 ] = "squad_lab";
	places[ 4 ] = "obj_panel";
	for ( i = 0; i < places.size; i++ )
		guy walk_to( getent( places[ i ], "targetname" ).origin, places[ i ], 25 );
	note( "PILOT_DONE" );
}

// Where the commissar of mission 2 runs, every two seconds until he falls.
commissars_way()
{
	for ( ;; )
	{
		men = getAiArray( "axis" );
		there = 0;
		for ( i = 0; i < men.size; i++ )
		{
			if ( !isSubStr( men[ i ].classname, "commissar" ) )
				continue;
			there = 1;
			if ( !isdefined( men[ i ].noted ) )
				men[ i ] thread how_he_dies();
			men[ i ].noted = true;
			note( "commissar at " + men[ i ].origin + ", health " + men[ i ].health + ", player " + int( distance( men[ i ].origin, level.player.origin ) ) + " off" );
		}
		if ( !there )
			note( "no commissar among " + men.size );
		wait( 2 );
	}
}

how_he_dies()
{
	for ( ;; )
	{
		self waittill( "damage", amount, by, way, at, how );
		who = "nobody";
		if ( isdefined( by ) && isdefined( by.classname ) )
			who = by.classname;
		note( "commissar hit for " + amount + " by " + who + ", " + how + ", health now " + self.health );
		if ( !isalive( self ) )
			return;
	}
}

// The first stair, node by node.
stair()
{
	wait( 5 );
	guy = level.squad[ 0 ];
	guy thread maps\_utility::magic_bullet_shield();
	guy walk_to( ( 660, -56, 96 ), "upper passage", 8 );
	guy walk_to( ( 552, 56, 96 ), "beside the upper door", 8 );
	guy walk_to( ( 520, 0, 96 ), "upper door", 8 );
	guy walk_to( ( 475, 0, 80 ), "stair, high", 8 );
	guy walk_to( ( 387, 0, 32 ), "stair, low", 8 );
	guy walk_to( ( 328, 0, 0 ), "steel door", 8 );
	guy walk_to( ( 200, 0, 0 ), "lounge", 8 );
	guy walk_to( getent( "obj_conference", "targetname" ).origin, "obj_conference", 15 );
	note( "PILOT_DONE" );
}

walk_to( spot, name, limit )
{
	started = gettime();
	self.goalradius = 24;
	self setgoalpos( spot );
	while ( distance( self.origin, spot ) > 70 && gettime() - started < limit * 1000 )
		wait( 0.2 );
	word = "reached ";
	if ( distance( self.origin, spot ) > 70 )
		word = "DID NOT REACH ";
	note( word + name + " in " + int( ( gettime() - started ) / 1000 ) + " s, stands at " + self.origin );
}

pilot()
{
	wait( 4 );
	level.player enableInvulnerability();
	settimescale( getdvarfloat( "pilot_speed" ) );
	thread soviets();

	// objective number, where the player has to be, trigger he has to use there
	if ( level.script == "ger_nordlicht" )
	{
		step( 1, "obj_blitz", "trig_blitz" );
		step( 2, "obj_hall" );
		step( 3, "obj_wagon", "trig_wagon" );
		while ( level.objective_number < 4 - getdvarint( "pilot_skip" ) )
			wait( 0.25 );
		for ( i = 1; i <= 3; i++ )
		{
			wait( 9 );
			note( "wagon at " + getent( "wagon", "targetname" ).origin[ 0 ] + ", player at " + level.player.origin + ", Soviets " + getAiArray( "axis" ).size );
			level notify( "fuel_" + i );
		}
		while ( level.objective_number < 5 - getdvarint( "pilot_skip" ) )		// does he really come off the wagon?
		{
			note( "crash: player at " + level.player.origin + ", men " + getAiArray( "axis" ).size );
			wait( 2 );
		}
		note( "after the crash: player at " + level.player.origin );
		step( 5, "obj_stores" );
		wait( 3 );
		level.player setorigin( getent( "squad_stores", "targetname" ).origin + ( 0, 260, 8 ) );
		wait( 8 );
		level.player setorigin( getent( "squad_stores", "targetname" ).origin + ( 0, -560, 8 ) );
		step( 6, "obj_shift", "trig_shift" );
		step( 7, "obj_b" );
		wait( 2 );
		level.player setorigin( getent( "trig_side_b", "targetname" ) getOrigin() );
		step( 8, "obj_launch" );
		step( 9, "obj_console", "trig_console" );
		step( 10, "obj_valve_1" );
		for ( i = 1; i <= 5; i++ )
		{
			level.player setorigin( getent( "obj_valve_" + i, "targetname" ).origin + ( 0, 0, -40 ) );
			wait( 5 );
			note( "valve " + level.valve + ", player at " + level.player.origin );
			getent( "trig_valve_" + i, "targetname" ) notify( "trigger", level.player );
		}
		step( 11, "obj_out" );
		wait( 34 );
		note( "MISSION OVER, kills " + level.kills );
		note( "PILOT_DONE" );
		return;
	}
	if ( level.script == "ger_base211" )
	{
		step( 1, "obj_mess" );
		step( 2, "obj_log", "trig_log" );
		step( 3, "obj_gun" );
		step( 4, "obj_way" );
		wait( 3 );
		level.player setorigin( getent( "squad_stair", "targetname" ).origin + ( 90, 0, 8 ) );
		wait( 4 );
		level.player setorigin( getent( "obj_down", "targetname" ).origin );
		step( 5, "obj_doctor" );
		step( 6, "obj_sign", "trig_sign" );
		step( 7, "obj_board", "trig_board" );
		wait( 6 );
		note( "in the air at " + level.player.origin + ", gates " + level.gates_left + ", trucks " + level.trucks.size );
		for ( i = 0; i < level.gates.size; i++ )
		{
			wait( 6 );
			for ( k = 0; k < 8; k++ )		// what guns() does with a hit
				maps\ger_base211::struck( level.gates[ i ].origin );
			for ( k = 0; k < 2; k++ )
				maps\ger_base211::struck( level.trucks[ i ].origin );
			wait( 0.5 );
			note( "gates left " + level.gates_left + ", player at " + level.player.origin );
		}
		wait( 26 );
		note( "MISSION OVER, kills " + level.kills );
		note( "PILOT_DONE" );
		return;
	}
	if ( level.script == "ger_tunguska" )
	{
		if ( getDvar( "pilot_caught" ) != "" )		// he stands under a lamp: what hits him, and how hard
		{
			wait( 4 );
			level.player disableInvulnerability();
			level.player thread hits();
			if ( getDvar( "pilot_caught" ) == "2" )		// or he runs straight into one
				level.player setorigin( level.guards[ 0 ].origin + vector_multiply( anglesToForward( level.guards[ 0 ].angles ), 60 ) + ( 0, 0, 1 ) );
			else
				level.player setorigin( ( -2300, 60, 1 ) );
			for ( i = 0; i < 40; i++ )
			{
				wait( 0.5 );
				note( "health " + level.player.health + " of " + level.player.maxhealth + ", hunting " + level.hunting + ", multiplier " + getDvar( "player_damageMultiplier" ) + ", accuracy " + level.player.attackerAccuracy );
			}
			note( "PILOT_DONE" );
			return;
		}
		if ( getDvar( "pilot_hunt" ) != "" )		// the pilot is seen, stands where nobody sees him, and is lost
		{
			wait( 5 );
			level.guards[ 0 ] maps\_ger_sneak::raise_alarm( ( -2360, 0, 0 ) );
			for ( i = 0; i < 24; i++ )
			{
				wait( 1.5 );
				text = "";
				for ( j = 0; j < level.guards.size; j++ )
				{
					if ( isalive( level.guards[ j ] ) && isdefined( level.guards[ j ].hunts ) )
						text += " " + j + ":" + int( distance( level.guards[ j ].origin, level.last_seen ) );
				}
				man = level.guards[ 0 ];
				note( "hunting " + level.hunting + ", unseen " + level.unseen + ", hunters" + text + "; first at " + man.origin + " goes to " + man.goalpos );
			}
			note( "PILOT_DONE" );
			return;
		}
		if ( getDvar( "pilot_lamp" ) != "" )		// shoot out the first lamp and see who comes
		{
			wait( 5 );
			lamp = getent( "outpost_lamp_1", "targetname" );
			getent( "outpost_lamp_1", "target" ) notify( "trigger", level.player );
			for ( i = 0; i < 14; i++ )
			{
				wait( 2 );
				man = level.guards[ 0 ];
				note( "lamp at " + lamp.origin + ", guard at " + man.origin + ", goes to " + man.goalpos + ", looking " + isdefined( man.looking ) + ", alarmed " + level.alarmed );
				if ( i == 9 )
					getent( "outpost_lamp_2", "target" ) notify( "trigger", level.player );
			}
			note( "PILOT_DONE" );
			return;
		}
		step( 1, "start_outpost" );
		step( 2, "obj_log", "trig_log" );
		step( 3, "start_shaft" );
		level.player setorigin( getent( "trig_shaft", "targetname" ) getOrigin() );
		step( 4, "start_pit" );
		wait( 6 );
		glass = getentarray( "lamp_glass", "targetname" );
		glass[ glass.size - 1 ] notify( "trigger", level.player );
		wait( 3 );
		note( "guards " + level.guards.size + ", alarmed " + level.alarmed + ", lit " + level.lit );
		level.player setorigin( getent( "obj_ring", "targetname" ).origin + ( -30, 0, -44 ) );
		getent( "trig_ring", "targetname" ) notify( "trigger", level.player );
		wait( 34 );
		note( "MISSION OVER, kills " + level.kills );
		note( "PILOT_DONE" );
		return;
	}
	if ( level.script == "ger_nachtlicht" )
	{
		step( 1, "obj_station" );
		level.player setorigin( getent( "trig_tunnel", "targetname" ) getOrigin() );
		wait( 2 );
		level.player setorigin( getent( "obj_station", "targetname" ).origin );
		step( 2, "obj_charge_2", "trig_charge_2" );
		wait( 20 );
		getent( "trig_charge_1", "targetname" ) notify( "trigger", level.player );
		wait( 5 );
		getent( "trig_charge_3", "targetname" ) notify( "trigger", level.player );
		step( 3, "obj_back" );
		step( 4, "obj_wall", "trig_wall" );
		step( 5, "obj_battery", "trig_battery" );
		step( 6, "obj_engine", "trig_engine" );
		step( 7, "obj_behind" );
		step( 8, "obj_down" );
		if ( getdvar( "pilot_end" ) == "break" )
			step( 9, "obj_break", "trig_break" );
		else
			step( 9, "obj_bell", "trig_bell" );
		wait( 30 );
		note( "MISSION OVER, charge " + level.charge );
		note( "PILOT_DONE" );
		return;
	}
	if ( level.script == "ger_eule" )
	{
		step( 1, "obj_hut" );
		if ( getdvarint( "pilot_skip" ) == 0 )
		{
			wait( 6 );
			note( "guards " + level.guards.size + ", alarmed " + level.alarmed );
		}
		step( 2, "obj_adit" );
		wait( 3 );
		level.player setorigin( getent( "squad_shaft", "targetname" ).origin + ( 90, 0, 8 ) );
		wait( 4 );
		level.player setorigin( getent( "obj_shaft", "targetname" ).origin );
		step( 4, "obj_charge_1", "trig_charge_1" );
		step( 5, "obj_charge_2", "trig_charge_2" );
		step( 6, "obj_charge_3", "trig_charge_3" );
		if ( isdefined( level.alarmed ) )
			note( "alarmed " + level.alarmed );
		step( 7, "obj_doctor" );
		while ( level.objective_number < 8 - getdvarint( "pilot_skip" ) )		// the doctor has much to say
			wait( 0.5 );
		thread commissars_way();
		level.player setorigin( ( 3600, 980, -184 ) );
		for ( i = 1; i <= 3; i++ )
		{
			wait( 4 );
			level.player setorigin( getent( "rear_goal_" + i, "targetname" ).origin + ( 0, 0, 8 ) );
			wait( 0.5 );
			level.player setorigin( getent( "trig_rear_" + i, "targetname" ) getOrigin() );
		}
		wait( 3 );
		level.player setorigin( getent( "flight_4", "targetname" ).origin + ( 200, 0, 8 ) );
		wait( 6 );
		thieves = getAiArray( "axis" );
		for ( i = 0; i < thieves.size; i++ )
		{
			if ( isSubStr( thieves[ i ].classname, "commissar" ) )
			{
				note( "the commissar stands at " + thieves[ i ].origin );
				thieves[ i ] doDamage( 900, thieves[ i ].origin, level.player );
			}
		}
		wait( 1 );
		level.player setorigin( getent( "obj_disc", "targetname" ).origin );
		wait( 22 );
		note( "MISSION OVER, kills " + level.kills );
		note( "PILOT_DONE" );
		return;
	}
	step( 1, "obj_conference" );
	step( 2, "obj_garden" );
	step( 3, "obj_inside" );
	step( 4, "squad_lounge" );
	step( 5, "obj_generator", "trig_generator" );
	step( 6, "obj_lab" );
	step( 7, "obj_panel", "trig_panel" );
	step( 8, "obj_lab" );
	step( 9, "obj_bell", "trig_bell" );
	wait( 14 );
	note( "MISSION OVER, charge " + level.charge );
	note( "PILOT_DONE" );
}

step( number, place, use )
{
	number -= getdvarint( "pilot_skip" );		// a run that starts later has fewer objectives
	if ( number < 1 )
		return;
	started = gettime();
	while ( level.objective_number < number )
	{
		wait( 0.25 );
		if ( gettime() - started > 200000 )
		{
			note( "STUCK before objective " + number );
			return;
		}
	}
	note( "objective " + number + " begins after " + int( ( gettime() - started ) / 1000 ) + " s, go to " + place );
	squad();
	wait( 3 );
	spot = getent( place, "targetname" ).origin;
	level.player setorigin( spot + ( 0, 0, 8 ) );
	wait( 1 );
	note( "player stands " + int( distance( level.player.origin, spot ) ) + " units from " + place + " at " + level.player.origin );
	if ( isdefined( use ) )
	{
		wait( 2 );
		getent( use, "targetname" ) notify( "trigger", level.player );
	}
}

// Do our own men follow?
squad()
{
	guys = getaiarray( "allies" );
	text = guys.size + " Germans, farthest from the player: ";
	far = 0;
	for ( i = 0; i < guys.size; i++ )
	{
		if ( distance( guys[ i ].origin, level.player.origin ) > far )
			far = distance( guys[ i ].origin, level.player.origin );
	}
	note( text + int( far ) );
}

// Every Soviet gets time to act; then it is noted whether he moved and fought.
soviets()
{
	for ( ;; )
	{
		guys = getaiarray( "axis" );
		for ( i = 0; i < guys.size; i++ )
		{
			if ( !isdefined( guys[ i ].pilot_seen ) )
			{
				guys[ i ].pilot_seen = true;
				guys[ i ] thread soviet();
			}
		}
		wait( 0.25 );
	}
}

soviet()
{
	if ( ( level.script == "ger_eule" || level.script == "ger_tunguska" ) && isSubStr( self.classname, "commissar" ) || getDvar( "pilot_lamp" ) + getDvar( "pilot_hunt" ) + getDvar( "pilot_caught" ) != "" )
		return;		// the chase, or the ending, needs him alive
	self endon( "death" );
	from = self.origin;
	wait( 14 );
	seen = "sees nobody";
	if ( isdefined( self.enemy ) )
		seen = "has an enemy";
	note( "Soviet from " + from + " moved " + int( distance( from, self.origin ) ) + ", " + seen + ", " + int( distance( self.origin, level.player.origin ) ) + " from the player" );
	self dodamage( self.health + 500, level.player.origin );
}

hits()
{
	for ( ;; )
	{
		self waittill( "damage", amount, who, direction, point, how );
		note( "HIT " + amount + " by " + how + " from " + int( distance( who.origin, self.origin ) ) + ", health now " + self.health );
	}
}

note( text )
{
	println( "PILOT " + int( gettime() / 1000 ) + ": " + text );
}
