// Made by tools/soldiers.py: change it there.
/*QUAKED actor_enemy_rus_commissar (1.0 0.25 0.0) (-16 -16 0) (16 16 72) SPAWNER FORCESPAWN UNDELETABLE ENEMYINFO
defaultmdl="char_rus_guard_commissar"
*/
main()
{
	self.animTree = "";
	self.team = "axis";
	self.type = "human";
	self.accuracy = 0.3;
	self.health = 250;
	self.weapon = "ak47";
	self.secondaryweapon = "beretta";
	self.sidearm = "beretta";
	self.grenadeWeapon = "fraggrenade";
	self.grenadeAmmo = 1;

	self setEngagementMinDist( 256.000000, 0.000000 );
	self setEngagementMaxDist( 640.000000, 900.000000 );

	switch( codescripts\character::get_random_character( 1 ) )
	{
	case 0:
		character\rus_commissar::main();
		break;
	}
}

spawner()
{
	self setspawnerteam( "axis" );
}

precache()
{
	character\rus_commissar::precache();

	precacheItem( "ak47" );
	precacheItem( "beretta" );
	precacheItem( "fraggrenade" );
}
