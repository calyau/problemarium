use strict;
use warnings;
use Test::More;
use File::Temp qw(tempdir);
use File::Path qw(make_path);
use File::Spec;
use IPC::Open3;
use Symbol qw(gensym);
use Digest::SHA qw(sha256_hex);
use Cwd qw(abs_path);
use Encode qw(encode);
use JSON::PP ();
use FindBin;
use lib "$FindBin::Bin/../lib";
use Problemarium::Replace;

my $repo = File::Spec->rel2abs("$FindBin::Bin/..");
my $tmp = tempdir('problemarium-replace-tests-XXXXXX', TMPDIR => 1, CLEANUP => 1);

sub put_file {
    my ($path, $data, $mode) = @_;
    make_path((File::Spec->splitpath($path))[1]);
    open my $fh, '>:raw', $path or die "$path: $!";
    print {$fh} $data or die "$path: $!";
    close $fh or die "$path: $!";
    chmod($mode // 0644, $path) or die "$path: $!";
}
sub get_file {
    my ($path) = @_;
    open my $fh, '<:raw', $path or die "$path: $!";
    local $/; return <$fh>;
}
sub invoke {
    my (@cmd) = @_;
    my $err = gensym;
    my $pid = open3(undef, my $out, $err, @cmd);
    local $/;
    my $stdout = <$out> // '';
    my $stderr = <$err> // '';
    waitpid($pid, 0);
    return ($? >> 8, $stdout, $stderr);
}
sub invoke_with_tmpdir {
    my ($tmpdir, @cmd) = @_;
    local $ENV{TMPDIR} = $tmpdir;
    return invoke(@cmd);
}
sub snap {
    my ($root) = @_;
    my %out;
    require File::Find;
    File::Find::find({ no_chdir => 1, wanted => sub {
        return unless -f $_;
        my $rel = File::Spec->abs2rel($File::Find::name, $root);
        $out{$rel} = [sha256_hex(get_file($File::Find::name)), (stat(_))[2] & 07777, (stat(_))[9]];
    } }, $root);
    return \%out;
}
sub tree_snap {
    my ($root) = @_;
    my %out;
    require File::Find;
    File::Find::find({ no_chdir => 1, wanted => sub {
        my $path = $File::Find::name;
        my $rel = File::Spec->abs2rel($path, $root);
        my @st = lstat($path);
        @st or die "lstat $path: $!";
        $out{$rel} = [($st[2] & 07777), $st[9], -d _ ? 'dir' : -f _ ? sha256_hex(get_file($path)) : 'other'];
    } }, $root);
    return \%out;
}
sub make_root {
    my ($name) = @_;
    my $root = File::Spec->catdir($tmp, $name);
    make_path($root);
    return $root;
}

my $root = make_root('literal');
my $file = "$root/a.TeX";
my $original = "  CP1252:\xE9\r\nkeep\rreplace replace\n";
put_file($file, $original, 0640);
put_file("$root/pattern.txt", "replace#%#R\r\nR#%#done\r", 0600);
my ($code, $out, $err) = invoke($^X, "$repo/replace.pl", $root, "$root/pattern.txt");
is($code, 0, 'pattern wrapper defaults to successful dry-run');
like($out, qr/^\+.*done done/m, 'dry-run writes an actual unified diff with ordered replacements');
is(get_file($file), $original, 'dry-run leaves bytes unchanged');
my ($file_pattern) = Problemarium::Replace::_parse_patterns(get_file("$root/pattern.txt"), 'fixture');
is($file_pattern->[0][0], 'replace', 'pattern parser preserves literal find bytes');
is($file_pattern->[1][0], 'R', 'CR/LF/CRLF pattern separators are supported');

my $apply_root = make_root('apply');
my $apply_file = "$apply_root/p.tex";
put_file($apply_file, "before before\r\n  untouched\xE9\r", 0751);
my $backup = File::Spec->catdir($tmp, 'recovery-apply');
($code, $out, $err) = invoke($^X, "$repo/larryreplace.pl", '--apply', '--backup-dir', $backup,
    $apply_root, 'before', 'after');
is($code, 0, 'literal wrapper accepts explicit apply with recovery directory');
is(get_file($apply_file), "after after\r\n  untouched\xE9\r", 'apply replaces every literal occurrence and preserves unrelated bytes/newlines');
is((stat($apply_file))[2] & 07777, 0751, 'apply preserves file mode');
is(get_file("$backup/p.tex"), "before before\r\n  untouched\xE9\r", 'recovery copy contains exact original bytes');
ok(-f "$backup/recovery-manifest.json", 'recovery manifest records path, mode and hash');

my $unicode_root = make_root("source-\xCE\x94");
my $unicode_name = "caf\xC3\xA9-\xCF\x80.tex";
my $unicode_file = "$unicode_root/$unicode_name";
my $unicode_root_actual = abs_path($unicode_root);
my $unicode_original = "old Unicode path\n";
put_file($unicode_file, $unicode_original, 0641);
my $unicode_patterns = "$tmp/unicode-patterns.txt";
put_file($unicode_patterns, "old#%#new\n", 0600);
my $unicode_backup = File::Spec->catdir($tmp, 'unicode-recovery');
($code, $out, $err) = invoke($^X, "$repo/replace.pl", '--apply', '--backup-dir', $unicode_backup,
    $unicode_root, $unicode_patterns);
diag($err) if $code != 0;
is($code, 0, 'public pattern wrapper applies with Unicode source and relative paths');
my $unicode_manifest = JSON::PP->new->utf8->decode(get_file("$unicode_backup/recovery-manifest.json"));
is(encode('UTF-8', $unicode_manifest->{source}), $unicode_root_actual,
   'Unicode source text encodes to the exact filesystem bytes');
is($unicode_manifest->{source_bytes_hex}, unpack('H*', $unicode_root_actual),
   'Unicode source has authoritative filesystem-byte hex');
is(encode('UTF-8', $unicode_manifest->{files}[0]{path}), $unicode_name,
   'Unicode relative-path text encodes to the exact filesystem bytes');
is($unicode_manifest->{files}[0]{path_bytes_hex}, unpack('H*', $unicode_name),
   'Unicode relative path has authoritative filesystem-byte hex');
is(get_file("$unicode_backup/$unicode_name"), $unicode_original,
   'Unicode manifest path locates the exact recovery bytes');
is(get_file($unicode_file), "new Unicode path\n", 'Unicode source receives the requested replacement');

my $byte_root = make_root('non-utf8-recovery');
my $byte_name = "invalid-\xFF.tex";
my $byte_file = "$byte_root/$byte_name";
my $byte_name_supported = eval { put_file($byte_file, "before non-UTF8 name\n", 0604); 1 };
SKIP: {
    skip 'filesystem does not support a non-UTF-8 pathname', 6 unless $byte_name_supported;
    my $byte_backup = File::Spec->catdir($tmp, 'non-utf8-recovery-copy');
    ($code, $out, $err) = invoke($^X, "$repo/larryreplace.pl", '--apply', '--backup-dir', $byte_backup,
        $byte_root, 'before', 'after');
    is($code, 0, 'public literal wrapper applies to a non-UTF-8 pathname');
    my $byte_manifest = JSON::PP->new->utf8->decode(get_file("$byte_backup/recovery-manifest.json"));
    ok(!defined($byte_manifest->{files}[0]{path}), 'non-UTF-8 relative path uses null display text');
    is($byte_manifest->{files}[0]{path_bytes_hex}, unpack('H*', $byte_name),
       'non-UTF-8 relative path retains authoritative filesystem-byte hex');
    is(get_file("$byte_backup/$byte_name"), "before non-UTF8 name\n",
       'non-UTF-8 manifest path bytes locate the exact recovery copy');
    is(get_file($byte_file), "after non-UTF8 name\n", 'non-UTF-8 named source receives the requested replacement');
    is($byte_manifest->{source_bytes_hex}, unpack('H*', abs_path($byte_root)),
       'non-UTF-8 fixture source also retains authoritative filesystem-byte hex');
}

my $metachar_root = make_root('literal-metacharacters');
put_file("$metachar_root/meta.tex", "a.b axb a.b\n", 0644);
($code, $out, $err) = invoke($^X, "$repo/larryreplace.pl", $metachar_root,
    'a.b', '$1\\literal');
is($code, 0, 'metacharacter strings are accepted as literal arguments');
ok(index($out, '+$1\\literal axb $1\\literal') >= 0,
   'regex metacharacters are not active in find or replacement strings');
my $missing_root = File::Spec->catdir($tmp, 'missing-root');
($code, $out, $err) = invoke($^X, "$repo/larryreplace.pl", $missing_root, 'a', 'b');
isnt($code, 0, 'missing source directory is diagnosed before traversal');

my $no_match_root = make_root('no-match');
my $no_match_file = "$no_match_root/x.tex";
put_file($no_match_file, "unaltered\n", 0604);
my $old_mtime = (stat($no_match_file))[9];
my $no_backup = File::Spec->catdir($tmp, 'recovery-no-match');
($code, $out, $err) = invoke($^X, "$repo/larryreplace.pl", '--apply', '--backup-dir', $no_backup,
    $no_match_root, 'absent', 'new');
is($code, 0, 'no-match apply is a successful no-op');
is(get_file($no_match_file), "unaltered\n", 'no-match bytes unchanged');
is((stat($no_match_file))[2] & 07777, 0604, 'no-match mode unchanged');
is((stat($no_match_file))[9], $old_mtime, 'no-match modification time unchanged');
ok(!-e $no_backup, 'no-match apply creates no recovery directory');
my $invalid_no_match_backup = "$no_match_root/invalid-recovery";
($code, $out, $err) = invoke($^X, "$repo/larryreplace.pl", '--apply', '--backup-dir', $invalid_no_match_backup,
    $no_match_root, 'also-absent', 'replacement');
isnt($code, 0, 'no-match apply still validates that recovery location is outside the source');
ok(!-e $invalid_no_match_backup, 'invalid no-match recovery location is not created');

my $empty_root = make_root('empty-replacement');
put_file("$empty_root/empty.tex", "remove this token\n", 0644);
my $empty_backup = File::Spec->catdir($tmp, 'recovery-empty-replacement');
($code, $out, $err) = invoke($^X, "$repo/larryreplace.pl", '--apply', '--backup-dir', $empty_backup,
    '--', $empty_root, 'token', '');
is($code, 0, 'explicit empty replacement is accepted after option terminator');
is(get_file("$empty_root/empty.tex"), "remove this \n", 'empty replacement removes only the literal match');

my $bad_root = make_root('invalid');
my $bad_file = "$bad_root/x.tex";
put_file($bad_file, "  keep\n", 0644);
my $snapshot = snap($bad_root);
for my $spec (["$tmp/missing-pattern", 'missing'], [do { my $p="$tmp/empty-pattern"; put_file($p, '', 0600); ($p,'empty') }],
              [do { my $p="$tmp/bad-pattern"; put_file($p, "ignored line\n", 0600); ($p,'malformed') }],
              [do { my $p="$tmp/empty-find-pattern"; put_file($p, "#%#replacement\n", 0600); ($p,'empty find') }]) {
    ($code, $out, $err) = invoke($^X, "$repo/replace.pl", '--apply', '--backup-dir', "$tmp/invalid-".$spec->[1], $bad_root, $spec->[0]);
    isnt($code, 0, "$spec->[1] pattern fails before any write");
}
is_deeply(snap($bad_root), $snapshot, 'all invalid patterns preserve source bytes, modes and timestamps');
($code, $out, $err) = invoke($^X, "$repo/larryreplace.pl", $bad_root, '');
isnt($code, 0, 'empty literal find is rejected');
($code, $out, $err) = invoke($^X, "$repo/larryreplace.pl", $bad_root, 'x');
isnt($code, 0, 'missing literal replacement argument is rejected');
for my $argv ([$repo . '/replace.pl'], [$repo . '/replace.pl', $bad_root],
              [$repo . '/larryreplace.pl'], [$repo . '/larryreplace.pl', $bad_root],
              [$repo . '/larryreplace.pl', $bad_root, 'find']) {
    ($code, $out, $err) = invoke($^X, @$argv);
    isnt($code, 0, 'each missing positional argument is rejected');
}
($code, $out, $err) = invoke($^X, "$repo/larryreplace.pl", '--apply', $bad_root, 'x', 'y');
isnt($code, 0, 'apply without recovery directory is rejected');
($code, $out, $err) = invoke($^X, "$repo/larryreplace.pl", '--apply', '--dry-run', '--backup-dir', "$tmp/conflict", $bad_root, 'x', 'y');
isnt($code, 0, 'contradictory modes are rejected');

my $boundary_root = make_root('backup-boundary');
put_file("$boundary_root/x.tex", "from\n", 0644);
my $inside_backup = "$boundary_root/recovery";
($code, $out, $err) = invoke($^X, "$repo/larryreplace.pl", '--apply', '--backup-dir', $inside_backup,
    $boundary_root, 'from', 'to');
isnt($code, 0, 'backup path inside selected tree is rejected');
ok(!-e $inside_backup, 'invalid in-tree backup path is not created');
make_path("$boundary_root/subdir");
my $dotdot_backup = "$boundary_root/subdir/../recovery-dotdot";
($code, $out, $err) = invoke($^X, "$repo/larryreplace.pl", '--apply', '--backup-dir', $dotdot_backup,
    $boundary_root, 'from', 'to');
isnt($code, 0, 'dot-dot backup alias inside selected tree is canonicalized and rejected');
ok(!-e "$boundary_root/recovery-dotdot", 'dot-dot backup alias is not created');
my $alias = "$tmp/source-alias";
symlink($boundary_root, $alias) or die "symlink source alias: $!";
my $alias_backup = "$alias/recovery";
($code, $out, $err) = invoke($^X, "$repo/larryreplace.pl", '--apply', '--backup-dir', $alias_backup,
    $boundary_root, 'from', 'to');
isnt($code, 0, 'symlinked backup alias into selected tree is resolved and rejected');
ok(!-e "$boundary_root/recovery", 'rejected backup alias does not create a directory');

my $native_boundary_root = make_root('backup-native-boundary');
put_file("$native_boundary_root/one.tex", "oldvalue\n", 0644);
my $native_patterns = "$tmp/native-patterns.txt";
put_file($native_patterns, "oldvalue#%#newvalue\n", 0600);
my $native_backup = "$native_boundary_root/..\\inside";
utime(1_000_000_000, 1_000_000_000, $native_boundary_root) or die "fix boundary directory mtime: $!";
my $native_before = tree_snap($native_boundary_root);
for my $wrapper (
    [$repo . '/larryreplace.pl', '--apply', '--backup-dir', $native_backup, $native_boundary_root, 'oldvalue', 'newvalue'],
    [$repo . '/replace.pl', '--apply', '--backup-dir', $native_backup, $native_boundary_root, $native_patterns],
) {
    ($code, $out, $err) = invoke($^X, @$wrapper);
    isnt($code, 0, 'both public wrappers reject a literal-backslash in-source recovery path');
    like($err, qr/backup directory must be outside selected source/,
         'literal-backslash recovery rejection names the outside-source rule');
    ok(!-e $native_backup, 'rejected literal-backslash recovery path is not created');
    is_deeply(tree_snap($native_boundary_root), $native_before,
              'rejected recovery path preserves source paths, bytes, modes and directory mtimes');
}

my $positive_root = make_root('backup-native-positive');
put_file("$positive_root/one.tex", "oldvalue\n", 0644);
my $positive_backup = "$tmp/outside\\recovery";
($code, $out, $err) = invoke($^X, "$repo/larryreplace.pl", '--apply', '--backup-dir', $positive_backup,
    $positive_root, 'oldvalue', 'newvalue');
is($code, 0, 'literal-backslash basename is allowed for a genuinely outside recovery directory');
is(get_file("$positive_backup/one.tex"), "oldvalue\n", 'outside literal-backslash recovery path contains original bytes');
is(get_file("$positive_root/one.tex"), "newvalue\n", 'outside literal-backslash recovery path permits the requested apply');

my $diff_boundary_root = make_root('diff-native-boundary');
put_file("$diff_boundary_root/one.tex", "oldvalue\n", 0644);
my $ordinary_tmpdir = "$diff_boundary_root/ordinary-tmp";
my $misleading_tmpdir = "$diff_boundary_root/..\\tmp";
make_path($ordinary_tmpdir, $misleading_tmpdir);
my $diff_patterns = "$tmp/diff-patterns.txt";
put_file($diff_patterns, "oldvalue#%#newvalue\n", 0600);
for my $case (
    [$repo . '/replace.pl', $diff_patterns, $ordinary_tmpdir],
    [$repo . '/larryreplace.pl', 'oldvalue', 'newvalue', $misleading_tmpdir],
) {
    my $tmp_parent = $case->[-1];
    utime(1_000_000_000, 1_000_000_000, $tmp_parent) or die "fix temporary parent mtime: $!";
    my $inside_before = tree_snap($diff_boundary_root);
    ($code, $out, $err) = invoke_with_tmpdir($tmp_parent, $^X, $case->[0], $diff_boundary_root,
        @{$case}[1 .. $#$case - 1]);
    isnt($code, 0, 'public dry-run rejects an inside-source temporary parent before workspace creation');
    like($err, qr/temporary diff workspace must be outside selected source/,
         'inside-source temporary parent rejection names the outside-source rule');
    is_deeply(tree_snap($diff_boundary_root), $inside_before,
              'rejected temporary parent preserves all paths, bytes, modes and fixed directory mtimes');
}
my $outside_tmpdir = "$tmp/outside-diff-tmp";
make_path($outside_tmpdir);
my $outside_diff_before = tree_snap($diff_boundary_root);
($code, $out, $err) = invoke_with_tmpdir($outside_tmpdir, $^X, "$repo/replace.pl",
    $diff_boundary_root, $diff_patterns);
is($code, 0, 'actual diff workspace is allowed under an outside temporary parent');
like($out, qr/^\+newvalue$/m, 'outside temporary parent still produces an actual unified diff');
is_deeply(tree_snap($diff_boundary_root), $outside_diff_before,
          'successful outside-parent dry-run leaves the selected source tree unchanged');

my $roll_root = make_root('rollback');
put_file("$roll_root/a.tex", "old-a\n", 0640);
put_file("$roll_root/b.tex", "old-b\n", 0750);
my $roll_backup = File::Spec->catdir($tmp, 'recovery-rollback');
my $roll_before = snap($roll_root);
my $publish_count = 0;
{
    local $Problemarium::Replace::RENAME_HOOK = sub {
        my ($from, $to, $purpose) = @_;
        if ($purpose eq 'publish' && ++$publish_count == 2) { $! = 5; return; }
        return rename($from, $to);
    };
    my $ok = eval { Problemarium::Replace::run_literal('--apply', '--backup-dir', $roll_backup,
        $roll_root, 'old-', 'new-'); 1 };
    ok(!$ok, 'injected later publication rename failure is reported');
    like($@, qr/publish .*Input\/output|all published files were rolled back/s, 'failure keeps the publish cause and reports rollback outcome');
}
is(get_file("$roll_root/a.tex"), "old-a\n", 'first published file is restored after later failure');
is(get_file("$roll_root/b.tex"), "old-b\n", 'failed publication leaves second original intact');
is((stat("$roll_root/a.tex"))[2] & 07777, 0640, 'rollback restores original mode');
is((stat("$roll_root/b.tex"))[2] & 07777, 0750, 'later original mode remains intact');
ok(-f "$roll_backup/recovery-manifest.json", 'rollback failure path retains recovery evidence');
is_deeply(snap($roll_root), $roll_before, 'rollback restores the exact original path/byte/mode/mtime snapshot');

my $failed_rollback_root = make_root('failed-rollback');
put_file("$failed_rollback_root/a.tex", "old-a\n", 0640);
put_file("$failed_rollback_root/b.tex", "old-b\n", 0750);
my $failed_rollback_backup = File::Spec->catdir($tmp, 'recovery-failed-rollback');
my $rename_count = 0;
my $rollback_ok = eval {
    local $Problemarium::Replace::RENAME_HOOK = sub {
        my ($from, $to, $purpose) = @_;
        if ($purpose eq 'publish' && ++$rename_count == 2) { $! = 5; return; }
        if ($purpose eq 'rollback') { $! = 13; return; }
        return rename($from, $to);
    };
    Problemarium::Replace::run_literal('--apply', '--backup-dir', $failed_rollback_backup,
        $failed_rollback_root, 'old-', 'new-'); 1;
};
ok(!$rollback_ok, 'failed rollback is separately reported');
like($@, qr/rollback failed/s, 'rollback diagnostic remains distinct from publication failure');
like($@, qr/publish .*Input\/output/s, 'failed rollback preserves the original publication cause');
ok(-f "$failed_rollback_backup/a.tex", 'failed rollback retains exact recovery copy');
ok(!glob("$failed_rollback_root/.problemarium-stage-*") , 'failed rollback cleans its sibling staging file');

my $pattern_content = get_file("$repo/pattern.txt");
my $parsed = Problemarium::Replace::_parse_patterns($pattern_content, 'pattern.txt');
is($parsed->[0][0], '\\probref{prob:', 'actual pattern.txt backslashes remain literal');
is($parsed->[0][1], '\\probref{', 'actual pattern.txt replacement remains literal');

my $hidden_root = make_root('hidden');
put_file("$hidden_root/visible.tex", "needle\n", 0644);
put_file("$hidden_root/.hidden/ignored.tex", "needle\n", 0644);
my $target = "$tmp/outside.tex";
put_file($target, "needle\n", 0644);
symlink($target, "$hidden_root/link.tex") or die "symlink: $!";
($code, $out, $err) = invoke($^X, "$repo/larryreplace.pl", $hidden_root, 'needle', 'changed');
is($code, 0, 'tree walk handles hidden directories and symbolic links');
like($out, qr/visible\.tex/, 'visible TeX file appears in dry-run');
unlike($out, qr/ignored\.tex|link\.tex/, 'hidden directory and symlink are not traversed');
is(get_file($target), "needle\n", 'symlink target outside selected tree remains unchanged');

put_file("$hidden_root/builds/run/Archive.tex", "needle\n", 0644);
my $build_backup = File::Spec->catdir($tmp, 'recovery-with-builds');
($code, $out, $err) = invoke($^X, "$repo/larryreplace.pl", '--apply', '--backup-dir', $build_backup,
    $hidden_root, 'needle', 'changed');
is($code, 0, 'replacement succeeds with a generated builds directory present');
is(get_file("$hidden_root/visible.tex"), "changed\n", 'replacement updates the selected source');
is(get_file("$hidden_root/builds/run/Archive.tex"), "needle\n",
    'replacement leaves generated book files unchanged');
unlike($out, qr{builds/run/Archive\.tex}, 'generated book is excluded from the replacement plan');

if ($> != 0) {
    my $locked_root = make_root('unwritable-stage');
    put_file("$locked_root/locked.tex", "before\n", 0644);
    chmod(0555, $locked_root) or die "chmod: $!";
    my $locked_backup = File::Spec->catdir($tmp, 'recovery-locked');
    ($code, $out, $err) = invoke($^X, "$repo/larryreplace.pl", '--apply', '--backup-dir', $locked_backup,
        $locked_root, 'before', 'after');
    isnt($code, 0, 'nonroot user cannot stage replacement in read-only source directory');
    is(get_file("$locked_root/locked.tex"), "before\n", 'staging failure leaves source unchanged');
    chmod(0755, $locked_root) or die "chmod: $!";

    my $unreadable = "$tmp/unreadable-pattern";
    put_file($unreadable, "needle#%#value\n", 0600);
    chmod(0000, $unreadable) or die "chmod: $!";
    ($code, $out, $err) = invoke($^X, "$repo/replace.pl", $bad_root, $unreadable);
    isnt($code, 0, 'nonroot process rejects an unreadable pattern file');
    chmod(0600, $unreadable) or die "chmod: $!";
} else {
    pass('nonroot source-directory permission check is assigned to Linux fixture');
    pass('nonroot source preservation check is assigned to Linux fixture');
    pass('nonroot unreadable-pattern check is assigned to Linux fixture');
}

done_testing();
