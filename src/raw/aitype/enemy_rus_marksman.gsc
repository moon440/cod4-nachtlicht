// Made by tools/soldiers.py: change it there.
/*QUAKED actor_enemy_rus_marksman (1.0 0.25 0.0) (-16 -16 0) (16 16 72) SPAWNER FORCESPAWN UNDELETABLE ENEMYINFO
defaultmdl="char_rus_guard_body1_2"
*/
main()
{
	self.animTree = "";
	self.team = "axis";
	self.type = "human";
	self.accuracy = 0.3;
	self.health = 100;
	self.weapon = "dragunov";
	self.secondaryweapon = "beretta";
	self.sidearm = "beretta";
	self.grenadeWeapon = "fraggrenade";
	self.grenadeAmmo = 1;

	self setEngagementMinDist( 512.000000, 256.000000 );
	self setEngagementMaxDist( 1500.000000, 2500.000000 );

	switch( codescripts\character::get_random_character( 2 ) )
	{
	case 0:
		character\rus_guard_b::main();
		break;
	case 1:
		character\rus_guard_c::main();
		break;
	}
}

spawner()
{
	self setspawnerteam( "axis" );
}

precache()
{
	character\rus_guard_b::precache();
	character\rus_guard_c::precache();

	precacheItem( "dragunov" );
	precacheItem( "beretta" );
	precacheItem( "fraggrenade" );
}
