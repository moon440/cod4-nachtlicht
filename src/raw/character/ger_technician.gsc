// Made by tools/soldiers.py: change it there.
main()
{
	self setModel( "char_ger_wermacht_body1_2" );
	self attach( "char_ger_waffen_head4_4", "", true );
	self attach( "char_ger_wermacht_softcap1", "", true );
	self attach( "char_ger_wermacht_gear4", "", true );
	self.voice = "russian";
}

precache()
{
	precacheModel( "char_ger_wermacht_body1_2" );
	precacheModel( "char_ger_waffen_head4_4" );
	precacheModel( "char_ger_wermacht_softcap1" );
	precacheModel( "char_ger_wermacht_gear4" );
}
