// Made by tools/soldiers.py: change it there.
main()
{
	self setModel( "char_rus_guard_body1_1" );
	self attach( "char_rus_guard_head3_3", "", true );
	self attach( "char_rus_guard_helm1", "", true );
	self attach( "char_rus_guard_body1_gear3_1", "", true );
	self.voice = "russian";
}

precache()
{
	precacheModel( "char_rus_guard_body1_1" );
	precacheModel( "char_rus_guard_head3_3" );
	precacheModel( "char_rus_guard_helm1" );
	precacheModel( "char_rus_guard_body1_gear3_1" );
}
