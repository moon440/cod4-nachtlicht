// Made by tools/soldiers.py: change it there.
/*QUAKED actor_enemy_rus_assault (1.0 0.25 0.0) (-16 -16 0) (16 16 72) SPAWNER FORCESPAWN UNDELETABLE ENEMYINFO
defaultmdl="char_rus_guard_body1_1"
*/
main()
{
	self.animTree = "";
	self.team = "axis";
	self.type = "human";
	self.accuracy = 0.2;
	self.health = 150;
	self.weapon = "ak47";
	self.secondaryweapon = "beretta";
	self.sidearm = "beretta";
	self.grenadeWeapon = "fraggrenade";
	self.grenadeAmmo = 1;

	self setEngagementMinDist( 128.000000, 0.000000 );
	self setEngagementMaxDist( 640.000000, 900.000000 );

	switch( codescripts\character::get_random_character( 4 ) )
	{
	case 0:
		character\rus_guard_a::main();
		break;
	case 1:
		character\rus_guard_b::main();
		break;
	case 2:
		character\rus_guard_c::main();
		break;
	case 3:
		character\rus_guard_d::main();
		break;
	}
}

spawner()
{
	self setspawnerteam( "axis" );
}

precache()
{
	character\rus_guard_a::precache();
	character\rus_guard_b::precache();
	character\rus_guard_c::precache();
	character\rus_guard_d::precache();

	precacheItem( "ak47" );
	precacheItem( "beretta" );
	precacheItem( "fraggrenade" );
}
