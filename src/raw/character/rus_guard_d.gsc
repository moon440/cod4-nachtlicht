// Made by tools/soldiers.py: change it there.
main()
{
	self setModel( "char_rus_guard_body1_2" );
	self attach( "char_rus_guard_head4_4", "", true );
	self attach( "char_rus_guard_ushankadown1", "", true );
	self attach( "char_rus_guard_body1_gear1_1", "", true );
	self.voice = "russian";
}

precache()
{
	precacheModel( "char_rus_guard_body1_2" );
	precacheModel( "char_rus_guard_head4_4" );
	precacheModel( "char_rus_guard_ushankadown1" );
	precacheModel( "char_rus_guard_body1_gear1_1" );
}
