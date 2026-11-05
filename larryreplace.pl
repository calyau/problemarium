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

# Maintained interface: default dry-run; use --apply --backup-dir NEW_DIR to write.
use strict;
use warnings;
use FindBin qw($RealBin);
use lib "$RealBin/lib";
use Problemarium::Replace;

exit Problemarium::Replace::run_literal(@ARGV);
