// Made by tools/soldiers.py: change it there.
main()
{
	self setModel( "char_rus_guard_body1_2" );
	self attach( "char_rus_guard_head2_2", "", true );
	self attach( "char_rus_guard_ushankaup1", "", true );
	self attach( "char_rus_guard_body1_gear2_1", "", true );
	self.voice = "russian";
}

precache()
{
	precacheModel( "char_rus_guard_body1_2" );
	precacheModel( "char_rus_guard_head2_2" );
	precacheModel( "char_rus_guard_ushankaup1" );
	precacheModel( "char_rus_guard_body1_gear2_1" );
}
