// Made by tools/soldiers.py: change it there.
main()
{
	self setModel( "char_ger_wermacht_body1_1" );
	self attach( "char_ger_waffen_head3_3", "", true );
	self attach( "char_ger_wermacht_helm_wire1", "", true );
	self attach( "char_ger_wermacht_gear3", "", true );
	self.voice = "russian";
}

precache()
{
	precacheModel( "char_ger_wermacht_body1_1" );
	precacheModel( "char_ger_waffen_head3_3" );
	precacheModel( "char_ger_wermacht_helm_wire1" );
	precacheModel( "char_ger_wermacht_gear3" );
}
