#!/usr/bin/perl

use strict;
use Cwd;

my $cwd = cwd();
print "$cwd \n";
opendir(vault, $cwd);
my @dirlist = readdir(vault);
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
        foreach $f (@files)
        {
        print "$f \n";
        if ($f =~ /.eps$/)
             {print "$dill\\$f \n";
             #my $cwd2 = cwd();
             #my $g = substr($f,5);
             #my $h = $g.".ps";
             #system "rename  $dill\\$f $h";
             #system "wordpad.exe $dill\\$f";
             system "epstopdf $dill\\$f";
             #system "ps2pdf $dill\\$f";
             }
        #else {}
        }
       }