package Problemarium::Builder;
use strict;
use warnings;
use Cwd qw(abs_path);
use Encode qw(decode encode FB_CROAK);
use File::Copy qw(copy);
use File::Basename qw(dirname);
use File::Path qw(make_path);
use File::Spec;
use File::Temp qw(tempdir);
use Getopt::Long qw(GetOptionsFromArray Configure);
use JSON::PP qw(encode_json);

sub _fail { die "Problemarium build: $_[0]\n" }
sub _slurp { my ($p)=@_; open my $fh, '<:raw', $p or _fail("cannot read '$p': $!"); local $/; my $x=<$fh>; close $fh or _fail("cannot close '$p': $!"); return $x }
sub _write { my ($p,$v)=@_; open my $fh, '>:raw', $p or _fail("cannot write '$p': $!"); print {$fh} $v or _fail("cannot write '$p': $!"); close $fh or _fail("cannot close '$p': $!") }
sub _dirs { my ($p)=@_; opendir my $dh,$p or _fail("cannot list '$p': $!"); my @v=sort grep { $_ ne '.' && $_ ne '..' && $_ !~ /^\./ && $_ !~ /^x/ && -d File::Spec->catdir($p,$_) } readdir $dh; closedir $dh or _fail("cannot close '$p': $!"); return @v }
sub _files { my ($p)=@_; opendir my $dh,$p or _fail("cannot list '$p': $!"); my @v=sort grep { $_ ne '.' && $_ ne '..' && -f File::Spec->catfile($p,$_) } readdir $dh; closedir $dh or _fail("cannot close '$p': $!"); return @v }
sub _matches { my ($dir,$wanted)=@_; my @all=_files($dir); my @m=grep { lc($_) eq lc($wanted) } @all; _fail("ambiguous case-insensitive match for '$wanted' in '$dir': ".join(', ',@m)) if @m>1; return $m[0] }
sub _select { my ($dir,$wanted,$optional)=@_; my $m=_matches($dir,$wanted); return $m if defined $m; return undef if $optional; _fail("missing required input '$wanted' in '$dir'") }
sub _mkdir { my ($p)=@_; return if -d $p; eval { make_path($p) }; _fail("cannot create directory '$p': $@") if $@ || !-d $p }
sub _copy { my ($from,$to)=@_; _mkdir((File::Spec->splitpath($to))[1]); copy($from,$to) or _fail("cannot copy '$from' to '$to': $!") }
sub _display { my ($s,$main)=@_; $s =~ s/^\d{2}-// if $main; $s =~ s/-/ /g; return $s }
sub _idcheck { my ($names,$kind,$main)=@_; return unless $main; my %seen; for (@$names) { my $re=$kind eq 'topic' ? qr/^(\d{2})-/ : qr/^(\d{3})-/; _fail("malformed $kind identifier '$_' (expected numeric prefix and hyphen)") unless /$re/; my $id=$1; _fail("duplicate $kind identifier $id") if $seen{$id}++ } }
sub _stem { my ($dir,$main)=@_; return $main ? substr($dir,4) : ($dir =~ /^\d/ ? substr($dir,4) : $dir) }
sub _title { my ($path)=@_; open my $fh, '<:encoding(cp1252)', $path or _fail("cannot read title '$path': $!"); local $/; my $s=<$fh>; close $fh or _fail("cannot close title '$path': $!"); $s='' unless defined $s; ($s)=split /\r\n|\r|\n/,$s,2; $s =~ s/%//g; $s =~ s/^\s+|\s+$//g; return $s }
sub _tex_uncomment {
 my ($s)=@_; $s =~ s/\r\n?/\n/g; my $out=''; my $slashes=0; my $comment=0;
 for my $ch (split //,$s) {
  if ($ch eq "\n") { $out.=$ch; $comment=0; $slashes=0; next }
  if ($comment) { next }
  if ($ch eq '%') { if ($slashes % 2) { $out.=$ch } else { $comment=1; next } }
  else { $out.=$ch }
  $slashes=$ch eq '\\' ? $slashes+1 : 0;
 }
 return $out;
}
sub _figmaps {
 my ($dir,$tex)=@_; my $body=_tex_uncomment(_slurp($tex)); my %req; while ($body =~ /\\fig\s*\{([^{}]+)\}/g) { $req{$1}=1 }
 my @pdf=grep { /\.pdf\z/i } _files($dir); my %map;
 for my $r (sort keys %req) { my @m=grep { lc($_) eq lc("$r.pdf") } @pdf; _fail("missing figure '$r.pdf' referenced by '$tex'") unless @m; _fail("ambiguous figure '$r.pdf' referenced by '$tex': ".join(', ',@m)) if @m>1; (my $stem=$m[0]) =~ s/\.pdf\z//i; $map{$r}=$stem }
 return \%map;
}
sub _figtex { my ($m)=@_; return join '',map { "\\expandafter\\def\\csname pmfig:$_\\endcsname{".$m->{$_}."}\n" } sort keys %$m }
sub _scan_collection {
 my ($root,$base,$main)=@_; my $collection=File::Spec->catdir($root,$base); _fail("missing source collection '$collection'") unless -d $collection;
 my @topics=_dirs($collection); _fail("no topics found in '$collection'") unless @topics; _idcheck(\@topics,'topic',$main);
 my @records; my @mapping;
 for my $topic (@topics) { my $tp=File::Spec->catdir($collection,$topic); my @problems=_dirs($tp); _fail("no problems in topic '$tp'") unless @problems; _idcheck(\@problems,'problem',$main);
  for my $problem (@problems) { my $pp=File::Spec->catdir($tp,$problem); my $stem=_stem($problem,$main); my $primary=_select($pp,"$stem.tex",0); my $solution=_select($pp,"$stem-Solution.tex",1); my $title=_title(File::Spec->catfile($pp,$primary)); my $files=[_files($pp)]; my @scripts=grep { /\.m\z/i && !/^x/i } @$files; my @movies=grep { /\.mov\z/i && !/^x/i } @$files; my @problem_scripts=grep { $_ !~ /sol\.m\z/i } @scripts; my @solution_scripts=grep { /sol\.m\z/i } @scripts; my %fig= %{_figmaps($pp,File::Spec->catfile($pp,$primary))};
   my %solfig; %solfig=%{_figmaps($pp,File::Spec->catfile($pp,$solution))} if defined $solution;
   my $r={topic=>$topic,topic_title=>_display($topic,$main),problem=>$problem,stem=>$stem,title=>$title,primary=>$primary,solution=>$solution,problem_scripts=>\@problem_scripts,solution_scripts=>\@solution_scripts,movies=>\@movies,figures=>{%fig,%solfig}};
   push @records,$r; push @mapping,{topic=>$topic,problem=>$problem,source=>File::Spec->catfile($collection,$topic,$problem,$primary),solution=>defined($solution)?File::Spec->catfile($collection,$topic,$problem,$solution):undef,figures=>$r->{figures}};
  }
 }
 return (\@topics,\@records,\@mapping);
}
sub _driver {
 my ($records)=@_; my $s="\\chapter{Problems}\n"; my %topic_seen;
 for my $r (@$records) { if (!$topic_seen{$r->{topic}}++) { $s.="\\topic{$r->{topic_title}}{$r->{topic}}\n" }
  $s.="\\begingroup\n"._figtex($r->{figures}); (my $primary_stem=$r->{primary}) =~ s/\.tex\z//i; $s.="\\inputproblem{$r->{title}}{$r->{problem}}{$primary_stem}\n";
  my @files=(@{$r->{problem_scripts}},@{$r->{movies}}); for my $f (@files) { my $rel=join '/', $r->{topic},$r->{problem},$f; $s.="\\inputfile{$rel}\n" if $f =~ /\.mov\z/i; $s.="\\inputscript{$f}{$r->{problem}}{$rel}\n" if $f =~ /\.m\z/i }
  $s.="\\endgroup\\newpage\n";
 }
 $s.="\\chapter{Solutions}\n"; %topic_seen=();
 for my $r (@$records) { if (!$topic_seen{$r->{topic}}++) { $s.="\\topic{$r->{topic_title}}{$r->{topic}}\n" }
  $s.="\\begingroup\n"._figtex($r->{figures}); $s.=defined($r->{solution}) ? "\\inputsolution{$r->{title}}{$r->{problem}}{".do{my $x=$r->{solution};$x=~s/\.tex\z//i;$x}."}\n" : "\\inputnosolution{$r->{title}}{$r->{problem}}\n";
  for my $f (@{$r->{solution_scripts}}) { my $rel=join '/', $r->{topic},$r->{problem},$f; $s.="\\inputscript{$f}{$r->{problem}}{$rel}\n" }
  $s.="\\endgroup\\newpage\n";
 }
 return $s."\\end{document}\n";
}
sub _attachments {
 my ($root,$stage,$base,$records)=@_; my @map;
 for my $r (@$records) { for my $f (@{$r->{problem_scripts}},@{$r->{solution_scripts}},@{$r->{movies}}) { my $from=File::Spec->catfile($root,$base,$r->{topic},$r->{problem},$f); my $dest=File::Spec->catfile($stage,'Auxfiles',$r->{topic},$r->{problem},$f); _copy($from,$dest); (my $relative=File::Spec->abs2rel($dest,$stage)) =~ s{\\}{/}g; push @map,{source=>$from,destination=>$relative,role=>($f =~ /\.mov\z/i||$f !~ /sol\.m\z/i?'problem':'solution')} } }
 return \@map;
}
sub _run_latex {
 my ($exe,$dir,$passes,$driver)=@_; for my $i (1..$passes) { my $log=File::Spec->catfile($dir,"pdflatex-pass-$i.log"); my $pid=fork(); _fail("cannot start pdflatex: $!") unless defined $pid; if (!$pid) { open STDOUT,'>',$log or die "log $log: $!"; open STDERR,'>&STDOUT' or die "redirect: $!"; chdir $dir or die "chdir $dir: $!"; exec {$exe} $exe,'-no-shell-escape','-halt-on-error','-interaction=nonstopmode',$driver; die "exec $exe: $!" }
  waitpid($pid,0); my $status=$?; if ($status != 0) { my $reason=($status == -1) ? "could not execute: $!" : (($status & 127) ? "was terminated by signal ".($status & 127) : "exited ".($status >> 8)); _fail("pdflatex pass $i $reason; see retained log '$log'") }
 }
}
sub run {
 my (%opt)=@_; my $main=$opt{collection} eq 'main'; my $coll=$main?'Problems':'ProblemsNew'; my $archive=$main?'archive':'archivenew'; my $driver=$main?'Archive.tex':'ArchiveNew.tex'; my $header=$main?'ArchiveHeader.tex':'ArchiveNewHeader.tex'; my $pdf=$main?'Archive.pdf':'ArchiveNew.pdf'; my $argv=$opt{argv};
 my $output; my $root=$opt{default_root}; my $pdflatex='pdflatex'; my $generate=0; my $help;
 Configure(qw(no_auto_abbrev no_ignore_case)); my $ok=GetOptionsFromArray($argv,'output=s'=>\$output,'source-root=s'=>\$root,'pdflatex=s'=>\$pdflatex,'generate-only'=>\$generate,'help'=>\$help);
 if (!$ok || @$argv) { print STDERR "Invalid arguments. Use --help.\n"; return 2 }
 if ($help) { my $script=$opt{collection} eq 'main' ? 'Archive.pl' : 'ArchiveNew.pl'; print "Usage: perl $script --output NEW_DIR [--source-root ROOT] [--pdflatex EXECUTABLE] [--generate-only]\n"; return 0 }
 if (!defined $output || !length $output) { print STDERR "--output NEW_DIR is required.\n"; return 2 }
 eval {
  $root=abs_path($root) or _fail("source root does not exist");
  my $out=_canonical_output($output,$root);
  my ($topics,$records,$inventory)=_scan_collection($root,$coll,$main);
  my $parent=dirname($out); _mkdir($parent);
  my $stage=tempdir('.problemarium-build-XXXXXX',DIR=>$parent,CLEANUP=>0);
  my $book=File::Spec->catdir($stage,$archive); _mkdir($book);
  my $source_dir=File::Spec->catdir($root,$coll); my $link=File::Spec->catfile($stage,$coll); symlink($source_dir,$link) or _fail("cannot link read-only source '$source_dir' to '$link': $!");
  _copy(File::Spec->catfile($root,$archive,$header),File::Spec->catfile($book,$header)); _copy(File::Spec->catfile($root,$archive,'nosolution.tex'),File::Spec->catfile($book,'nosolution.tex'));
  my $attachments=_attachments($root,$stage,$coll,$records);
  my $header_text=decode('cp1252',_slurp(File::Spec->catfile($book,$header)),FB_CROAK);
  _write(File::Spec->catfile($book,$driver),encode('cp1252',$header_text._driver($records),FB_CROAK));
  _write(File::Spec->catfile($stage,'inventory.json'),encode_json({collection=>$coll,topics=>scalar(@$topics),problems=>scalar(@$records),inputs=>$inventory,attachments=>$attachments}));
  if (!$generate) { my $path=$pdflatex =~ m{/} ? _resolve_exec($pdflatex) : _find_exec($pdflatex); _run_latex($path,$book,3,$driver); my $p=File::Spec->catfile($book,$pdf); _fail("pdflatex reported success but PDF is missing or empty: '$p'") unless -s $p }
  rename($stage,$out) or _fail("cannot publish completed output '$out' from retained staging '$stage': $!");
  print "Built ".scalar(@$records)." problems in '$out'".($generate?" (generate-only)":"")."\n";
  1;
 } or do { my $e=$@||'unknown error'; print STDERR $e; return 1 };
 return 0;
}
sub _resolve_exec { my ($name)=@_; my $path=File::Spec->rel2abs($name); _fail("pdflatex executable is missing or not executable: '$path'") unless -f $path && -x $path; return $path }
sub _find_exec { my ($name)=@_; for my $p (split /:/,$ENV{PATH}//'') { my $x=File::Spec->rel2abs(File::Spec->catfile($p,$name)); return $x if -f $x && -x $x } _fail("cannot find pdflatex '$name' on PATH") }
sub _canonical_output {
 my ($requested,$source)=@_; my $absolute=File::Spec->rel2abs($requested); my @parts=File::Spec->splitdir($absolute); my $path=File::Spec->rootdir;
 for my $part (@parts) { next if !defined($part) || $part eq '' || $part eq File::Spec->curdir; if ($part eq File::Spec->updir) { $path=dirname($path); next }
  $path=File::Spec->catfile($path,$part);
  if (-l $path) { my $resolved=abs_path($path); _fail("output path has dangling or unresolvable symlink ancestor '$path'") unless defined $resolved; $path=$resolved }
  elsif (-e $path) { my $resolved=abs_path($path); _fail("cannot resolve output path ancestor '$path'") unless defined $resolved; $path=$resolved }
 }
 my $target=$path; _fail("output already exists (including symlink): '$target'") if -e $target || -l $target;
 my $ancestor=$target; $ancestor=dirname($ancestor) while !-d $ancestor;
 my @source_stat=stat($source); _fail("cannot stat source root '$source'") unless @source_stat;
 while (1) { my @st=stat($ancestor); _fail("cannot stat output parent '$ancestor'") unless @st; _fail("output must be outside selected source tree '$source'") if $st[0]==$source_stat[0] && $st[1]==$source_stat[1]; my $parent=dirname($ancestor); last if $parent eq $ancestor; $ancestor=$parent }
 return $target;
}
1;
