// Made by tools/soldiers.py: change it there.
main()
{
	self setModel( "char_ger_wermacht_body1_1" );
	self attach( "char_ger_waffen_head1_1", "", true );
	self attach( "char_ger_wermacht_helm1", "", true );
	self attach( "char_ger_wermacht_gear1", "", true );
	self.voice = "russian";
}

precache()
{
	precacheModel( "char_ger_wermacht_body1_1" );
	precacheModel( "char_ger_waffen_head1_1" );
	precacheModel( "char_ger_wermacht_helm1" );
	precacheModel( "char_ger_wermacht_gear1" );
}
