use strict;
use warnings;
use Test::More;
use File::Temp qw(tempdir);
use File::Path qw(make_path);
use File::Spec;
use Cwd qw(abs_path);
use File::Find qw(find);
use Digest::SHA qw(sha256_hex);
use IPC::Open3 qw(open3);
use Symbol qw(gensym);

my $repo = abs_path('.');
my $tmp = tempdir('problemarium check with spaces XXXX', TMPDIR => 1, CLEANUP => 1);
my $root = File::Spec->catdir($tmp, 'source');
my $problem = File::Spec->catdir($root, 'Problems', '01-Topic', '001-Example');
my $templates = File::Spec->catdir($root, 'books', 'main');
my $tools = File::Spec->catdir($tmp, 'TeX tools');
make_path($problem, $templates, $tools);

sub write_file {
    my ($path, $text) = @_;
    open my $fh, '>', $path or die "$path: $!";
    print {$fh} $text or die "$path: $!";
    close $fh or die "$path: $!";
}

write_file(File::Spec->catfile($problem, 'Example.tex'), "% Example\nSome content.\n");
write_file(File::Spec->catfile($templates, 'ArchiveHeader.tex'), "% Header\n");
write_file(File::Spec->catfile($templates, 'nosolution.tex'), "No solution\n");
my $tex = File::Spec->catfile($tools, 'pdflatex');
my $kpsewhich = File::Spec->catfile($tools, 'kpsewhich');
write_file($tex, "#!$^X\n" . <<'PERL');
die "Unexpected rendering during --check\n" unless @ARGV == 1 && $ARGV[0] eq '--version';
exit 7 if $ENV{PROBLEMARIUM_TEST_BAD_TEX};
print "Fixture pdfTeX\n";
PERL
write_file($kpsewhich, "#!$^X\n" . <<'PERL');
exit 1 if $ARGV[0] eq ($ENV{PROBLEMARIUM_TEST_MISSING_PACKAGE} // '');
print "$ARGV[0]\n";
PERL
chmod 0755, $tex, $kpsewhich or die $!;

sub invoke {
    my ($perl, $script, @args) = @_;
    my $err = gensym;
    my $pid = open3(undef, my $out, $err, $perl, File::Spec->catfile($repo, $script), @args);
    my $stdout = do { local $/; <$out> } // '';
    my $stderr = do { local $/; <$err> } // '';
    waitpid($pid, 0);
    return ($? >> 8, $stdout, $stderr);
}

sub snapshot {
    my @rows;
    find({no_chdir => 1, wanted => sub {
        if (-d $File::Find::name) {
            push @rows, "$File::Find::name/";
            return;
        }
        return unless -f $File::Find::name;
        open my $fh, '<:raw', $File::Find::name or die $!;
        local $/;
        push @rows, "$File::Find::name " . sha256_hex(<$fh> // '');
    }}, $tmp);
    return join "\n", sort @rows;
}

my $before = snapshot();
my ($code, $out, $err) = invoke($^X, 'Archive.pl', '--check', '--source-root', $root, '--pdflatex', $tex);
is($code, 0, 'check accepts a complete fixture environment without an output argument');
like($out, qr/Perl v5\.44\.0/, 'check reports the selected Perl version');
like($out, qr/Fixture pdfTeX/, 'check actually runs TeX version inspection');
like($out, qr/1 problems in Problems/, 'check validates the selected collection');
like($out, qr/Ready to generate the PDF/, 'successful check reports readiness');
is($err, '', 'successful check has no error diagnostic');
is(snapshot(), $before, 'check changes no fixture file and creates no build artifacts');

($code, $out, $err) = invoke($^X, 'Archive.pl', '--check', '--source-root', $root,
    '--pdflatex', File::Spec->catfile($tmp, 'missing pdflatex'));
is($code, 1, 'missing explicit TeX executable fails check');
like($err, qr/missing or not executable/, 'missing TeX diagnostic identifies the problem');

{
    local $ENV{PROBLEMARIUM_TEST_BAD_TEX} = 1;
    ($code, $out, $err) = invoke($^X, 'Archive.pl', '--check', '--source-root', $root, '--pdflatex', $tex);
    is($code, 1, 'a failed TeX version command fails check');
    like($err, qr/pdflatex --version failed/, 'failed TeX command has a diagnostic');
}
{
    local $ENV{PROBLEMARIUM_TEST_MISSING_PACKAGE} = 'hyperref.sty';
    ($code, $out, $err) = invoke($^X, 'Archive.pl', '--check', '--source-root', $root, '--pdflatex', $tex);
    is($code, 1, 'missing LaTeX package fails check');
    like($err, qr/missing LaTeX package 'hyperref.sty'/, 'missing package is named');
}

my $unused = File::Spec->catfile($tmp, 'unused kpsewhich');
rename $kpsewhich, $unused or die $!;
($code, $out, $err) = invoke($^X, 'Archive.pl', '--check', '--source-root', $root, '--pdflatex', $tex);
is($code, 1, 'TeX without its package lookup tool fails check');
like($err, qr/cannot find executable kpsewhich/, 'missing lookup tool has a diagnostic');
rename $unused, $kpsewhich or die $!;

for my $script ('Archive.pl', 'ArchiveNew.pl') {
    my $output = File::Spec->catfile($tmp, "$script output");
    ($code, $out, $err) = invoke($^X, $script, '--check', '--output', $output);
    is($code, 2, "$script rejects check combined with output");
    ok(!-e $output, "$script conflicting arguments create no output");
    ($code, $out, $err) = invoke($^X, $script, '--check', '--generate-only');
    is($code, 2, "$script rejects check combined with generate-only");
    ($code, $out, $err) = invoke($^X, $script, '--help');
    is($code, 0, "$script help succeeds");
    like($out, qr/--check/, "$script help describes check");
}

($code, $out, $err) = invoke($^X, 'ArchiveNew.pl', '--check', '--pdflatex', $tex);
is($code, 0, 'staged wrapper checks its actual collection');
like($out, qr/problems in ProblemsNew/, 'staged check selects ProblemsNew');

SKIP: {
    skip 'native macOS bootstrap requires Homebrew Perl and MacTeX', 3
        unless $^O eq 'darwin' && -x '/opt/homebrew/opt/perl/bin/perl5.44.0'
        && -x '/Library/TeX/texbin/pdflatex';
    local $ENV{PATH} = '/usr/bin:/bin';
    ($code, $out, $err) = invoke('/usr/bin/perl', 'Archive.pl', '--check');
    is($code, 0, 'system Perl with a minimal PATH bootstraps a complete native check');
    like($out, qr/Perl v5\.44\.0.*perl5\.44\.0/, 'bootstrap re-executes Homebrew Perl 5.44.0');
    is($ENV{PATH}, '/usr/bin:/bin', 'bootstrap leaves the invoking process PATH alone');
}

done_testing();
