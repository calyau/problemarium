#
# perl script to recursively replace multiple strings in multiple files.
#
# written by Rainer Hillebrand
# (rainer.hillebrand@muenster.de, http://www.muenster.de/~hillebra/)
#
# It is being placed in the public domain. It may be
# used for commercial use only by prior arrangement with
# the author.  It may not in any circumstances be resold to
# another party.  You are free to make non-commercial use of
# the ideas and algorithms that this code represents as long
# as you do not merely re-phrase it or port it to another
# language.  If you use any of the code from this program in
# another program, that resulting program must be placed
# under the GNU Copyleft or similar agreement and source code
# from that program must be made available to all who want it.
#
#
# Version 0.82,  14/03/2003
#  minor bug
#
# Version 0.81,  12/03/2003
#  lines in the pattern file without the pattern separator #%# are ignored
#
# Version 0.8,  07/03/2003
#  some minor changes for efficiency,
#  overwrites the files only if changes have been made
#
# Version 0.7,  27/02/2003
#  some documentation added
#
# Version 0.6
#  customize if only the first occurrence and white spaces shall be replaced
#
# Version 0.5
#  removes also leading spaces
#
# Version 0.4,  12/02/2000
#  replaces only ASCII files
#
# Version 0.3,  30/07/1999
#
# Version 0.2,  15/03/1999
#
# Version 0.1,  15/01/1999
#  first rough version
#
# usage:   perl replace.pl <directory> <pattern_file>
# example: perl replace.pl /work/rh/html /temp/pattern.txt
#
# <directory> is the source of the directory tree
# <pattern_file> is the file containing the patterns to be be replaced.
#    The pattern #%# separates the old string and the new string.
#    An example in one file:
#
#      oldpattern#%#newpattern
#      second_oldpattern#%#second_newpattern
#

# Shared implementation of the retained replacement utilities.

package Problemarium::Replace;

use strict;
use warnings;
use bytes;
use Cwd qw(abs_path);
use File::Basename qw(dirname basename);
use File::Path qw(make_path remove_tree);
use File::Spec;
use File::Temp qw(tempdir tempfile);
use Fcntl qw(:DEFAULT);
use JSON::PP ();
use Digest::SHA qw(sha256_hex);
use Encode qw(encode decode FB_CROAK LEAVE_SRC);

our $RENAME_HOOK; # Private test seam: production callers never configure this.

sub _fail { die "Problemarium::Replace: $_[0]\n" }

sub _rename_checked {
    my ($from, $to, $purpose) = @_;
    if ($RENAME_HOOK) {
        my $ok = $RENAME_HOOK->($from, $to, $purpose);
        $ok or _fail("$purpose '$to': $!");
        return 1;
    }
    rename($from, $to) or _fail("$purpose '$to': $!");
    return 1;
}

sub _read_bytes {
    my ($path) = @_;
    open my $fh, '<:raw', $path or _fail("cannot read '$path': $!");
    local $/;
    my $data = <$fh>;
    defined $data or $data = '';
    close $fh or _fail("cannot close '$path': $!");
    return $data;
}

sub _manifest_path {
    my ($path) = @_;
    my $bytes = $path;
    if (utf8::is_utf8($path)) {
        my $characters = $path;
        $bytes = encode('UTF-8', $characters, FB_CROAK | LEAVE_SRC);
    }
    my $decode_copy = $bytes;
    my $text;
    eval { $text = decode('UTF-8', $decode_copy, FB_CROAK | LEAVE_SRC); 1 }
        or $text = undef;
    return ($text, unpack('H*', $bytes));
}

sub _inside_source {
    my ($candidate, $root, $candidate_exists) = @_;
    my $root_path = abs_path($root);
    defined $root_path && -d $root_path or _fail("cannot resolve selected source directory '$root': $!");
    my @root_stat = stat($root_path);
    @root_stat or _fail("cannot stat selected source directory '$root_path': $!");

    my $current = $candidate_exists ? $candidate : dirname($candidate);
    while (1) {
        my $resolved = abs_path($current);
        defined $resolved && -d $resolved or _fail("cannot resolve directory ancestor '$current': $!");
        my @stat = stat($resolved);
        @stat or _fail("cannot stat directory ancestor '$resolved': $!");
        return 1 if $stat[0] == $root_stat[0] && $stat[1] == $root_stat[1];
        my $parent = dirname($resolved);
        return 0 if $parent eq $resolved;
        $current = $parent;
    }
}

sub _write_new {
    my ($path, $data, $mode) = @_;
    sysopen my $fh, $path, O_WRONLY | O_CREAT | O_EXCL, $mode
        or _fail("cannot create '$path': $!");
    binmode $fh;
    my $offset = 0;
    while ($offset < length($data)) {
        my $written = syswrite($fh, $data, length($data) - $offset, $offset);
        defined $written && $written > 0 or _fail("cannot write '$path': $!");
        $offset += $written;
    }
    close $fh or _fail("cannot close '$path': $!");
    chmod($mode, $path) or _fail("cannot preserve mode on '$path': $!");
    return 1;
}

sub _parse_patterns {
    my ($bytes, $path) = @_;
    length($bytes) or _fail("pattern file '$path' is empty");
    my @lines = split /\r\n|\r|\n/, $bytes, -1;
    my @patterns;
    for my $number (1 .. @lines) {
        my $line = $lines[$number - 1];
        next if $line =~ /^\s*$/;
        my $at = index($line, '#%#');
        $at >= 0 or _fail("malformed pattern at '$path' line $number (expected #%#)");
        my $find = substr($line, 0, $at);
        my $replace = substr($line, $at + 3);
        length($find) or _fail("empty find string at '$path' line $number");
        push @patterns, [$find, $replace];
    }
    @patterns or _fail("pattern file '$path' has no valid patterns");
    return \@patterns;
}

sub _parse_args {
    my ($kind, @args) = @_;
    my ($apply, $dry, $backup);
    my @positional;
    my $options = 1;
    while (@args) {
        my $arg = shift @args;
        if ($options && $arg eq '--') { $options = 0; next; }
        if ($options && $arg eq '--apply') { $apply = 1; next; }
        if ($options && $arg eq '--dry-run') { $dry = 1; next; }
        if ($options && $arg eq '--backup-dir') {
            @args or _fail('--backup-dir requires a path');
            defined $backup and _fail('--backup-dir may be specified once');
            $backup = shift @args;
            length($backup) or _fail('--backup-dir path must not be empty');
            next;
        }
        $options && $arg =~ /^--/ and _fail("unknown option '$arg'");
        push @positional, $arg;
    }
    $apply && $dry and _fail('--apply and --dry-run cannot be combined');
    $backup && !$apply and _fail('--backup-dir requires --apply');
    $apply && !defined($backup) and _fail('--apply requires --backup-dir NEW_DIR');
    if ($kind eq 'file') {
        @positional == 2 or _fail('usage: replace.pl [--dry-run | --apply --backup-dir NEW_DIR] DIR PATTERN_FILE');
        my ($root, $pattern_path) = @positional;
        -f $pattern_path && -r $pattern_path or _fail("pattern file is missing or unreadable: '$pattern_path'");
        my $patterns = _parse_patterns(_read_bytes($pattern_path), $pattern_path);
        return ($root, $patterns, $apply, $backup);
    }
    @positional == 3 or _fail('usage: larryreplace.pl [--dry-run | --apply --backup-dir NEW_DIR] DIR FIND REPLACE');
    my ($root, $find, $replace) = @positional;
    length($find) or _fail('find string must not be empty');
    return ($root, [[$find, $replace]], $apply, $backup);
}

sub _replace_all {
    my ($bytes, $find, $replacement) = @_;
    my $out = '';
    my $offset = 0;
    while (1) {
        my $at = index($bytes, $find, $offset);
        last if $at < 0;
        $out .= substr($bytes, $offset, $at - $offset) . $replacement;
        $offset = $at + length($find);
    }
    return $out . substr($bytes, $offset);
}

sub _transformed {
    my ($bytes, $patterns) = @_;
    my $new = $bytes;
    for my $pair (@$patterns) {
        $new = _replace_all($new, $pair->[0], $pair->[1]);
    }
    return $new;
}

sub _collect_files {
    my ($root) = @_;
    my @files;
    my @skipped;
    my @dirs = ($root);
    while (@dirs) {
        my $dir = pop @dirs;
        opendir my $dh, $dir or _fail("cannot list directory '$dir': $!");
        my @names = sort grep { $_ ne '.' && $_ ne '..' } readdir $dh;
        closedir $dh or _fail("cannot close directory '$dir': $!");
        for my $name (@names) {
            next if $dir eq $root && $name eq 'builds';
            next if $name =~ /^\./ && -d File::Spec->catfile($dir, $name) && !-l File::Spec->catfile($dir, $name);
            my $path = File::Spec->catfile($dir, $name);
            my @st = lstat($path);
            @st or _fail("cannot inspect '$path': $!");
            if (-l _) { push @skipped, $path; next; }
            if (-d _) { push @dirs, $path; next; }
            push @files, $path if -f _ && $name =~ /\.tex\z/i;
        }
    }
    return ([sort @files], [sort @skipped]);
}

sub _diff_for {
    my ($old, $new, $rel, $tmpdir) = @_;
    my ($oldfh, $oldpath) = tempfile('before-XXXXXX', DIR => $tmpdir, UNLINK => 0);
    binmode $oldfh; print {$oldfh} $old or _fail("cannot write temporary diff input: $!");
    close $oldfh or _fail("cannot close temporary diff input: $!");
    my ($newfh, $newpath) = tempfile('after-XXXXXX', DIR => $tmpdir, UNLINK => 0);
    binmode $newfh; print {$newfh} $new or _fail("cannot write temporary diff input: $!");
    close $newfh or _fail("cannot close temporary diff input: $!");
    open my $pipe, '-|', 'diff', '-u', '-L', "$rel (before)", '-L', "$rel (after)", $oldpath, $newpath
        or _fail("cannot start diff for '$rel': $!");
    binmode $pipe;
    local $/;
    my $output = <$pipe> // '';
    close $pipe;
    my $status = $?;
    unlink $oldpath; unlink $newpath;
    ($status & 127) == 0 or _fail("diff terminated by signal for '$rel'");
    my $code = $status >> 8;
    $code == 0 || $code == 1 or _fail("diff failed for '$rel' with exit $code");
    return $output;
}

sub _backup_location {
    my ($root, $backup) = @_;
    my $parent = abs_path(dirname($backup));
    defined $parent && -d $parent or _fail("backup parent must exist: '$backup'");
    my $path = File::Spec->catdir($parent, basename($backup));
    (-e $path || -l $path) and _fail("backup directory already exists: '$path'");
    _inside_source($path, $root, 0)
        and _fail("backup directory must be outside selected source: '$path'");
    return $path;
}

sub _stage_file {
    my ($path, $data, $mode) = @_;
    my ($fh, $tmp) = tempfile('.problemarium-stage-XXXXXX', DIR => dirname($path), UNLINK => 0);
    binmode $fh;
    my $ok = eval {
        my $offset = 0;
        while ($offset < length($data)) {
            my $n = syswrite($fh, $data, length($data) - $offset, $offset);
            defined $n && $n > 0 or _fail("cannot stage '$path': $!");
            $offset += $n;
        }
        close $fh or _fail("cannot close staged '$path': $!");
        chmod($mode, $tmp) or _fail("cannot preserve mode while staging '$path': $!");
        1;
    };
    if (!$ok) {
        my $error = $@ || "cannot stage '$path'";
        close $fh if defined fileno($fh);
        unlink($tmp) or $error .= "; cannot remove staging file '$tmp': $!" if -e $tmp;
        die $error;
    }
    return $tmp;
}

sub _cleanup_stages {
    my ($items) = @_;
    my @errors;
    for my $item (@$items) {
        next unless defined($item->{temp}) && -e $item->{temp};
        unlink($item->{temp}) or push @errors, "$item->{temp}: $!";
    }
    return @errors;
}

sub _apply_changes {
    my ($root, $backup, $changes) = @_;
    my $backup_path = _backup_location($root, $backup);
    return 0 unless @$changes;
    my @staged;
    my @published;
    my $stage_error;
    eval {
        make_path($backup_path, {error => \my $errors});
        @$errors and _fail("cannot create recovery directory '$backup_path'");
        for my $change (@$changes) {
            my $rel = File::Spec->abs2rel($change->{path}, $root);
            my $copy = File::Spec->catfile($backup_path, $rel);
            make_path(dirname($copy));
            _write_new($copy, $change->{old}, $change->{mode});
            push @staged, { %$change, rel => $rel, temp => _stage_file($change->{path}, $change->{new}, $change->{mode}) };
        }
        my ($source_text, $source_hex) = _manifest_path($root);
        my $manifest = {
            format => 1,
            source => $source_text,
            source_bytes_hex => $source_hex,
            files => [map {
                my ($path_text, $path_hex) = _manifest_path($_->{rel});
                { path => $path_text, path_bytes_hex => $path_hex,
                    mode => $_->{mode}, sha256 => sha256_hex($_->{old}) }
            } @staged],
        };
        _write_new(File::Spec->catfile($backup_path, 'recovery-manifest.json'), JSON::PP->new->utf8->canonical->pretty->encode($manifest), 0600);
        for my $item (@staged) {
            my $current = _read_bytes($item->{path});
            $current eq $item->{old} or _fail("source changed during apply; refusing to overwrite '$item->{rel}'");
            _rename_checked($item->{temp}, $item->{path}, 'publish');
            push @published, $item;
        }
        1;
    } or $stage_error = $@ || 'unknown apply failure';

    if ($stage_error) {
        if (@published) {
            my @rollback_errors;
            for my $item (reverse @published) {
                my $restore;
                eval {
                    $restore = _stage_file($item->{path}, $item->{old}, $item->{mode});
                    _rename_checked($restore, $item->{path}, 'rollback');
                    undef $restore;
                    1;
                } or do {
                    my $error = $@ || 'unknown rollback failure';
                    if (defined($restore) && -e $restore) {
                        unlink($restore) or $error .= "; cannot clean rollback staging file '$restore': $!";
                    }
                    push @rollback_errors, "$item->{rel}: $error";
                };
            }
            my @cleanup_errors = _cleanup_stages(\@staged);
            if (@rollback_errors) {
                push @rollback_errors, map { "staging cleanup: $_" } @cleanup_errors;
                _fail("$stage_error; rollback failed; recovery evidence retained at '$backup_path': " . join('; ', @rollback_errors));
            }
            @cleanup_errors and _fail("$stage_error; files rolled back but staging cleanup failed: " . join('; ', @cleanup_errors) . "; recovery evidence retained at '$backup_path'");
            _fail("$stage_error; all published files were rolled back; recovery evidence retained at '$backup_path'");
        }
        my @cleanup_errors = _cleanup_stages(\@staged);
        if (-d $backup_path) {
            my $remove_errors;
            remove_tree($backup_path, { error => \$remove_errors });
            push @cleanup_errors, map { my ($path, $message) = %$_; "$path: $message" } @$remove_errors if $remove_errors;
        }
        @cleanup_errors and _fail("$stage_error; cleanup failed: " . join('; ', @cleanup_errors));
        _fail($stage_error);
    }
    return scalar @$changes;
}

sub run_file { return _run('file', @_); }
sub run_literal { return _run('literal', @_); }

sub _run {
    my ($kind, @args) = @_;
    my ($root_arg, $patterns, $apply, $backup) = _parse_args($kind, @args);
    my $root = abs_path($root_arg);
    defined $root && -d $root or _fail("source directory does not exist: '$root_arg'");
    my ($files, $skipped) = _collect_files($root);
    print STDERR "Skipping symlink: $_\n" for @$skipped;
    my @changes;
    for my $path (@$files) {
        my $old = _read_bytes($path);
        my @st = stat($path);
        @st or _fail("cannot stat '$path': $!");
        my $new = _transformed($old, $patterns);
        next if $new eq $old;
        my $rel = File::Spec->abs2rel($path, $root);
        push @changes, { path => $path, rel => $rel, old => $old, new => $new, mode => $st[2] & 07777 };
    }
    my $diff_parent_arg = File::Spec->tmpdir;
    my $diff_parent = abs_path($diff_parent_arg);
    defined $diff_parent && -d $diff_parent
        or _fail("cannot resolve temporary diff parent '$diff_parent_arg': $!");
    !_inside_source($diff_parent, $root, 1)
        or _fail("temporary diff workspace must be outside selected source: '$diff_parent'");
    my $diff_dir = tempdir('problemarium-diff-XXXXXX', DIR => $diff_parent, CLEANUP => 1);
    my $diff_abs = abs_path($diff_dir);
    defined $diff_abs && -d $diff_abs && !_inside_source($diff_abs, $root, 1)
        or _fail("temporary diff workspace must be outside selected source: '$diff_dir'");
    for my $change (@changes) {
        print "$change->{rel}:\n";
        print _diff_for($change->{old}, $change->{new}, $change->{rel}, $diff_dir);
    }
    if ($apply) {
        my $written = _apply_changes($root, $backup, \@changes);
        print "Applied $written changed file(s); recovery: $backup\n" if $written;
        print "No matching files; no files written and no recovery directory created.\n" unless $written;
    } else {
        print "Dry run: " . scalar(@changes) . " file(s) would change.\n";
    }
    return 0;
}

1;
