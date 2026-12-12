package Problemarium::Bootstrap;
use strict;
use warnings;
use Cwd qw(abs_path);
use File::Spec;

sub prepare {
    return unless $^O eq 'darwin';

    my @perl_dirs = ('/opt/homebrew/opt/perl/bin', '/usr/local/opt/perl/bin');
    my @fallbacks = grep { -d $_ } (@perl_dirs, '/Library/TeX/texbin');
    my %seen;
    $ENV{PATH} = join ':', grep { !$seen{$_}++ }
        (split(/:/, $ENV{PATH} // ''), @fallbacks);

    return if $^V eq v5.44.0;
    for my $dir (@perl_dirs) {
        my $perl = File::Spec->catfile($dir, 'perl5.44.0');
        next unless -f $perl && -x $perl;
        return if abs_path($perl) eq abs_path($^X);
        exec {$perl} $perl, $0, @ARGV;
        die "Problemarium bootstrap: cannot start '$perl': $!\n";
    }
}

1;
