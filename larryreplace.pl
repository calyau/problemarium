#!/usr/bin/perl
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

# Shall all occurences of the pattern be replaced? If yes, then set the following
# variable to 1.
$replaceall = 1;

# Shall all leading whitespaces be replaced? If yes, then set the following
# variable to 1.
$replacespace = 0;

#----------There is nothing to change for you below this line------
$directory = $ARGV[0];
$find_string = $ARGV[1];
$replace_string = $ARGV[2];

if (($directory || $find_string || $replace_string) eq '') {
die("usage: perl larryreplace.pl <directory> <find string> <replace string> \n")
}

&readpatternfile;

&scan_files($directory);

&replacepattern;

#--------------------------------------------------------------------------
sub  readpatternfile {
@patterns = ();
$line = $find_string . "#%#" . $replace_string;
#if (-f $patternfile) {
#open(PATTERN,"<$patternfile") || return;
#while ($line = <PATTERN>) {
#chomp $line;
#if ($line =~ /\Q#%#\E/) {
push (@patterns, $line);
#}
#}
#close (PATTERN);
#}
}
#--------------------------------------------------------------------------
sub  scan_files {
my ($scandir) = shift;
my (@scandirs,@files,$newdir,$list);
opendir(DIR,$scandir) || warn "can't opendir $scandir: $!\n";
@scandirs = grep {!(/^\./) && -d "$scandir/$_"} readdir(DIR);
rewinddir(DIR);
@files = grep {(/\.tex$/) && -T "$scandir/$_"} readdir(DIR); # ignores hidden UNIX-like files like .htaccess
closedir (DIR);
for $list(0..$#scandirs) {
$newdir = "$scandir/$scandirs[$list]";
&scan_files ($newdir); # scans recursively
}
for $list(0..$#files) {
if (-z $files[$list] or $files[$list] =~ /(\.\$\$\$|\.bak)$/) {
next # if has zero size, or is a backup file
}
push (@filesfound, "$scandir/$files[$list]");
}
return 1;
}
#--------------------------------------------------------------------------
sub replacepattern{
foreach $source (@filesfound){
@newfile = ();
print $source, ":\n";
open (FILE, "<$source") || die "Can't open $source: $!.";
@file = <FILE>;
close (FILE);
$found = 0;
foreach $line (@file){
$line =~ s|^[ \t]+|| if $replacespace;
if (not $found or $replaceall) {
foreach $string (@patterns){
($old, $new) = split('#%#', $string, 2);
if ($line =~ s|\Q$old\E|$new|g){
print '   ', $line;
$found = 1;
}
}
}
push (@newfile, $line);
}
if ($found or $replacespace) {
open (FILE, ">$source") || die "Can't open $source: $!.";
print FILE @newfile;
close FILE;
}
}
}