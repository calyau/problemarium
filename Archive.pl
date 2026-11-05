#!/usr/bin/env perl
use strict;
use warnings;
use FindBin;
use lib "$FindBin::Bin/lib";
use Problemarium::Builder;
exit Problemarium::Builder::run(collection => 'main', default_root => $FindBin::Bin, argv => \@ARGV);
