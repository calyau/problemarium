#!/usr/bin/env perl

#Script created by Ross Hatten
#Modified by Larry Hawe


use strict;


my $dir = "Problems"; #sets initial search directory
my @topiclist = do dirlisterx($dir); #maps initial search direcory
my $titledreturn= do topicspacer(@topiclist);
my %topichash = %{$titledreturn};
my $f;
my @topicpaths = sort keys %topichash; # pulls list of topics

foreach my $topicvar (@topicpaths)
{
        my $dir = "Problems/$topicvar";
        my @problemlist = do dirlister($dir);
        my $titledproblem = do problemspacer($topicvar, @problemlist);
        @{$topichash{$topicvar}}[1] = $titledproblem;


}



open(header, "Archive/ArchiveHeader.tex") or die "Can't open ArchiveHeader.tex: $!";
my @latex = <header>;
close header;
#my $scriptblurb = '%This file was created by the perlscript Archive.pl and any changes made by hand will be overwritten the next time the script is run unless the file is moved / renamed%';

#@latex[0] = $scriptblurb;
push @latex, "\n\ \\chapter{Problems} \n";
system "del Archive\\Auxfiles /Q";       #clears old Auxfiles
foreach my $topicvar (@topicpaths)
{
   push @latex, "\\topic{@{$topichash{$topicvar}}[0]}{$topicvar} \n";
   my @problempaths = sort keys %{@{$topichash{$topicvar}}[1]};
   foreach my $problemvar (@problempaths)
   {
      opendir(filelist, "Problems\\$topicvar\\$problemvar");
      my @files = readdir(filelist);
      my $stripped = substr($problemvar,4);
      push @latex, "\\inputproblem{@{$topichash{$topicvar}[1]}{$problemvar}}{$problemvar}{$stripped} \n";
      foreach $f (@files)
      {
         unless ($f =~ /^x/)
         {
            if ($f =~ /(\.mov|\.m)$/)   #put which extensions to use as aux files "\.m" or "\.mov"
            {
               system "copy Problems\\$topicvar\\$problemvar\\$f Archive\\Auxfiles /-Y";
               unless ($f =~ /\.m$/)
               {
                  push @latex, "\\inputfile{$f} \n";
               }
            }
            if ($f =~ /\.m$/)
            {
               unless ($f =~ /sol\.m$/)
               {
               push @latex, "\\inputscript{$f}{$problemvar} \n";
               }
            }
         }
      }
      push @latex, "\\newpage \n";
   }
}

push @latex, "\\chapter{Solutions} \n";
foreach my $topicvar (@topicpaths)
{
   push @latex, "\\topic{@{$topichash{$topicvar}}[0]}{$topicvar} \n";
   my @problempaths = sort keys %{@{$topichash{$topicvar}}[1]};
   foreach my $problemvar (@problempaths)
   {
      opendir(filelist, "Problems\\$topicvar\\$problemvar");

      my @files = readdir(filelist);
      my $stripped = substr($problemvar,4);
      if (-f "Problems/$topicvar/$problemvar/$stripped-Solution.tex")
      {
         push @latex, "\\inputsolution{@{$topichash{$topicvar}[1]}{$problemvar}}{$problemvar}{$stripped-Solution} \n";
      }
      else
      {
         push @latex, "\\inputnosolution{@{$topichash{$topicvar}[1]}{$problemvar}}{$problemvar} \n";
      }
      foreach $f (@files)
      {
         if ($f =~ /sol.m$/)
         {
            unless ($f =~ /^x/)
            {
             push @latex, "\\inputscript{$f}{$problemvar} \n";
            }
         }
      }
      push @latex, "\\newpage \n";
   }
}


push @latex, '\end{document}';

chdir("Archive");
open(outfile, ">Archive.tex")  or die "Can't create Archive.tex: $!";
print outfile "@latex";
close outfile;

system "mkdir \outfiles";
system "pdflatex Archive.tex -aux-directory outfiles"; #launches pdflatex to create Archive.pdf. Ran 3 times.
system "pdflatex Archive.tex -aux-directory outfiles"; #launches pdflatex to create Archive.pdf. Ran 3 times.
system "pdflatex Archive.tex -aux-directory outfiles"; #launches pdflatex to create Archive.pdf. Ran 3 times.
system "rmdir outfiles /S /Q";    #cleans up aux files created by pdflatex

sub dirlister
{
     my $dir = @_[0];
     opendir(topic, $dir);
     my @dirlist=readdir(topic);

     my $n=1;       #start at 1 for problem numbering, delete first element later with splice
     my $number=0;       #this string becomes number appended to problem directory
     my @problemlist;
     my $newdir;
     foreach my $foldercheck (@dirlist)
     {
          unless ($foldercheck =~ /^[(x|\W]/)
          {
               $number=sprintf("%03.0f",$n); #makes index number 3 digit number with no decimal
               my $stripped = substr($foldercheck, 0,3);     #strips number out of directory name to test if directory has correct number
               unless ($stripped =~ $number)   #checks to see if problem is already numbered, and if so the number matches current problem number
               {
                    if ($foldercheck =~ /^\d\d\d/)  # if the problem has an incorrect number
                    {
                         my $strippeddir = substr($foldercheck,3);
                         $newdir = $number.$strippeddir;
                    }
                    else
                    {

                         $newdir = $number."-".$foldercheck;
                    }
                    rename "$dir/$foldercheck","$dir/$newdir/" or die "Can't rename $foldercheck: $!"; #renames directory to numbered directory
                    print "$foldercheck renamed to $newdir \n";  #tells user if problem numbering occurs
                    $foldercheck = $newdir; #makes pointer the newly created directory
               }
          @problemlist[$n] = ("$foldercheck");
          $n=$n+1;


          }
     }

     splice(@problemlist, 0, 1);    #delete first element of @problemlist

     return @problemlist;
}


sub dirlisterx
{
        my $dir = @_[0];
        opendir(vault, $dir);
        my @dirlist=readdir(vault);

        my $n=0;
        my @topiclist;

        foreach my $foldercheck (@dirlist)
        {
                unless ($foldercheck =~ /^[(x|\W]/)
                {

                        @topiclist[$n] = ("$foldercheck");
                        $n=$n+1;

                }
        }


        return @topiclist;
}


sub topicspacer
{
        my @namelist = @_;
        my %names = map {$namelist[$_], $_ +1 } 0..$#namelist;

        foreach (@namelist)
        {
                my $addspaces = $_;
                $addspaces = substr($addspaces,3); #strips directory name of 2 digit number plus dash, "01-Topic" becomes "Topic"
                $addspaces =~  s/[-]/ /g;
                $names{$_} = [$addspaces, 1];

        }


        my $spacedreturn = \%names;
        return $spacedreturn;
}



sub problemspacer
{
        my ($topicname, @namelist) = @_;
        my %names = map {$namelist[$_], $_ +1 } 0..$#namelist;   #make hash, keys are from name list, vals are 1 to size of namelist

        foreach (@namelist)
        {
                my $dirname = $_;
                my $filename = substr($dirname, 4);  #file name is dir name minus the 3 digit problem number and dash
                open(snarf, "Problems/$topicname/$dirname/$filename.tex") or die "Can't open $filename.tex: $!";
                                   #This allows Directory to be numbered, file name is directory name
                                   #minus the 3 digit number and dash.
                my $problemtitle = <snarf>;  #gets first line from tex file
                $problemtitle =~  s/[%]//g;  #deletes all '%' characters from problem title
                $problemtitle =~ s/^\s+//; #strips beginning of string of any white spaces
                chop $problemtitle if $problemtitle =~ /\n/;
                $problemtitle =~ s/\s+$//; #strips end of string of any white spaces

                $names{$_} = $problemtitle;
        }

        my $titledproblem = \%names;
        return $titledproblem;
}



sub solutioncheck
{
    my $topicdir=@_[0];
    my $problemvar=@_[1];
    my $filename=@_[2];
    if (-f "$topicdir/$problemvar/$filename-solution.tex")
    {
        push @latex, "\\inputsolution{$problemvar} \n";
    }
}