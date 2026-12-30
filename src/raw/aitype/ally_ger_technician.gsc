// Made by tools/soldiers.py: change it there.
/*QUAKED actor_ally_ger_technician (0.0 0.25 1.0) (-16 -16 0) (16 16 72) SPAWNER FORCESPAWN UNDELETABLE ENEMYINFO
defaultmdl="char_ger_wermacht_body1_2"
*/
main()
{
	self.animTree = "";
	self.team = "allies";
	self.type = "human";
	self.accuracy = 0.1;
	self.health = 150;
	self.weapon = "mp44";
	self.secondaryweapon = "beretta";
	self.sidearm = "beretta";
	self.grenadeWeapon = "fraggrenade";
	self.grenadeAmmo = 0;

	self setEngagementMinDist( 256.000000, 0.000000 );
	self setEngagementMaxDist( 512.000000, 768.000000 );

	switch( codescripts\character::get_random_character( 1 ) )
	{
	case 0:
		character\ger_technician::main();
		break;
	}
}

spawner()
{
	self setspawnerteam( "allies" );
}

precache()
{
	character\ger_technician::precache();

	precacheItem( "mp44" );
	precacheItem( "beretta" );
	precacheItem( "fraggrenade" );
}
