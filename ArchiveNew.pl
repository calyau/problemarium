#!/usr/bin/env perl
# Historical generator credits: original archive script created by Ross Hatten;
# modified by Larry Hawe. The maintained entrypoint now uses the shared builder.
use strict;
use warnings;
use FindBin;
use lib "$FindBin::Bin/lib";
use Problemarium::Bootstrap;
Problemarium::Bootstrap::prepare();
require Problemarium::Builder;
exit Problemarium::Builder::run(collection => 'staged', default_root => $FindBin::Bin, argv => \@ARGV);
