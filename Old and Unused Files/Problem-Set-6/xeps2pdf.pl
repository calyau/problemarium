#!/usr/bin/perl

use strict;
use Cwd;

my $cwd = cwd();
print "$cwd \n";
opendir(vault, $cwd);
my @dirlist = readdir(vault);
#print "@dirlist";
my $n =0;
my @dumb;
my $duh;
my @files;
my $f;

foreach $duh (@dirlist)
{ unless ($duh =~ /^[(n|\W]/)
  {    @dumb[$n] = ("$duh");
        $n=$n+1;
  }
}

foreach my $dill (@dumb)
       {
        print "$dill \n";
        opendir(filelist, $dill);
        @files = readdir(filelist);
        foreach my $f (@files)
        {
         if ($f =~ /.eps$/)
         {
         system "epstopdf $dill\\$f";
        }
        }
       }