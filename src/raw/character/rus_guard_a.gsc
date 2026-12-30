// Made by tools/soldiers.py: change it there.
main()
{
	self setModel( "char_rus_guard_body1_1" );
	self attach( "char_rus_guard_head1_1", "", true );
	self attach( "char_rus_guard_helm1", "", true );
	self attach( "char_rus_guard_body1_gear1_1", "", true );
	self.voice = "russian";
}

precache()
{
	precacheModel( "char_rus_guard_body1_1" );
	precacheModel( "char_rus_guard_head1_1" );
	precacheModel( "char_rus_guard_helm1" );
	precacheModel( "char_rus_guard_body1_gear1_1" );
}
