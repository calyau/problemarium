package Problemarium::Builder;
use strict;
use warnings;
use Cwd qw(abs_path);
use Encode qw(decode encode FB_CROAK);
use File::Copy qw(copy);
use File::Basename qw(dirname);
use File::Find qw(find);
use File::Path qw(make_path);
use File::Spec;
use File::Temp qw(tempdir);
use Digest::SHA qw(sha256_hex);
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
sub _solution_state { my ($path)=@_; return 'absent' unless defined $path; my $s=_tex_uncomment(_slurp($path)); $s =~ s/\s+/ /g; $s =~ s/^ | $//g; return 'placeholder' if $s eq '' || $s eq 'The solution for this problem is not available.'; return 'nonempty' }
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
 for my $r (sort keys %req) { my @m=grep { lc($_) eq lc("$r.pdf") } @pdf; _fail("missing figure '$r.pdf' referenced by '$tex'") unless @m; _fail("ambiguous figure '$r.pdf' referenced by '$tex': ".join(', ',@m)) if @m>1; $map{$r}=$m[0] }
 return \%map;
}
sub _figtex { my ($m)=@_; return join '',map { "\\expandafter\\def\\csname pmfig:$_\\endcsname{".$m->{$_}."}\n" } sort keys %$m }
sub _reject_source_symlink {
 my ($path)=@_;
 _fail("source symlink is not supported: '$path'") if -l $path;
}
sub _check_source_symlinks {
 my ($collection,$templates,$header)=@_;
 _reject_source_symlink($collection);
 _reject_source_symlink($templates);
 _reject_source_symlink(File::Spec->catfile($templates,$header));
 _reject_source_symlink(File::Spec->catfile($templates,'nosolution.tex'));
 return unless -d $collection;
 find({ no_chdir=>1, wanted=>sub { _reject_source_symlink($File::Find::name) } }, $collection);
}
sub _template_dir {
 my ($root,$main,$legacy)=@_;
 my $books=File::Spec->catdir($root,'books'); _reject_source_symlink($books);
 my $current=File::Spec->catdir($books,$main?'main':'staged');
 return $current if -e $current || -l $current;
 return File::Spec->catdir($root,$legacy);
}
sub _scan_collection {
 my ($root,$base,$main)=@_; my $collection=File::Spec->catdir($root,$base); _fail("missing source collection '$collection'") unless -d $collection;
 my @topics=_dirs($collection); _fail("no topics found in '$collection'") unless @topics; _idcheck(\@topics,'topic',$main);
 my @records; my @mapping;
 for my $topic (@topics) { my $tp=File::Spec->catdir($collection,$topic); my @problems=_dirs($tp); _fail("no problems in topic '$tp'") unless @problems; _idcheck(\@problems,'problem',$main);
  for my $problem (@problems) { my $pp=File::Spec->catdir($tp,$problem); my $stem=_stem($problem,$main); my $primary=_select($pp,"$stem.tex",0); my $solution=_select($pp,"$stem-Solution.tex",1); my $title=_title(File::Spec->catfile($pp,$primary)); my $files=[_files($pp)]; my @scripts=grep { /\.m\z/i && !/^x/i } @$files; my @movies=grep { /\.mov\z/i && !/^x/i } @$files; my @problem_scripts=grep { $_ !~ /sol\.m\z/i } @scripts; my @solution_scripts=grep { /sol\.m\z/i } @scripts; my %fig= %{_figmaps($pp,File::Spec->catfile($pp,$primary))};
   my %solfig; %solfig=%{_figmaps($pp,File::Spec->catfile($pp,$solution))} if defined $solution;
   my $r={topic=>$topic,topic_title=>_display($topic,$main),problem=>$problem,stem=>$stem,title=>$title,primary=>$primary,solution=>$solution,solution_state=>_solution_state(defined($solution)?File::Spec->catfile($pp,$solution):undef),problem_scripts=>\@problem_scripts,solution_scripts=>\@solution_scripts,movies=>\@movies,figures=>{%fig,%solfig}};
   push @records,$r; my $source=join '/', $base,$topic,$problem,$primary; my $solution_source=defined($solution)?join('/',$base,$topic,$problem,$solution):undef; push @mapping,{topic=>$topic,problem=>$problem,title=>$title,primary_filename=>$primary,solution_filename=>$solution,source=>$source,solution=>$solution_source,solution_state=>$r->{solution_state},figures=>$r->{figures}};
  }
 }
 my ($stable,$aliases)=_reference_model($base,\@records);
 for my $entry (@mapping) { my ($r)=grep { $_->{topic} eq $entry->{topic} && $_->{problem} eq $entry->{problem} } @records; my $p='id:'._scope_id($base,$r,'P'); my $s='id:'._scope_id($base,$r,'S'); my @p_alias=grep { keys(%{$aliases->{$_}})==1 && exists $aliases->{$_}{$p} } keys %$aliases; my @s_alias=grep { keys(%{$aliases->{$_}})==1 && exists $aliases->{$_}{$s} } keys %$aliases; $entry->{references}={problem=>$p,solution=>$s,problem_aliases=>[sort @p_alias],solution_aliases=>[sort @s_alias]} }
 return (\@topics,\@records,\@mapping);
}
sub _tex_escape_arg { my ($v)=@_; $v =~ s/([#\$%&_{}])/\\$1/g; return $v }
sub _scope_id { my ($collection,$r,$role)=@_; return join '/', $collection,$r->{topic},$r->{problem},$role }
sub _reference_model {
 my ($collection,$records)=@_; my (%stable,%aliases);
 for my $r (@$records) { my $p='id:'._scope_id($collection,$r,'P'); my $s='id:'._scope_id($collection,$r,'S'); $stable{$p}=1; $stable{$s}=1; $aliases{$r->{title}}{$p}=1; $aliases{$r->{title}.' Solution'}{$s}=1 }
 return (\%stable,\%aliases);
}
sub _driver {
 my ($collection,$records)=@_; my ($stable,$aliases)=_reference_model($collection,$records); my $s='';
 for my $id (sort keys %$stable) { $s.="\\pmDeclareStable{"._tex_escape_arg($id)."}\n" }
 my %unique_alias;
 for my $alias (sort keys %$aliases) { my @targets=sort keys %{$aliases->{$alias}}; if (@targets==1) { $s.="\\pmDeclareAlias{"._tex_escape_arg($alias)."}{"._tex_escape_arg($targets[0])."}\n"; $unique_alias{$targets[0]}=$alias } else { $s.="\\pmDeclareAmbiguous{"._tex_escape_arg($alias)."}\n" } }
 $s.="\\chapter{Problems}\n"; my %topic_seen;
 for my $r (@$records) { if (!$topic_seen{$r->{topic}}++) { $s.="\\topic{$r->{topic_title}}{$r->{topic}}\n" }
  my $p='id:'._scope_id($collection,$r,'P'); my $pa=$unique_alias{$p}//'';
  $s.="\\begingroup\n"._figtex($r->{figures}); $s.="\\inputproblem{$r->{title}}{$r->{problem}}{$r->{primary}}{"._tex_escape_arg($pa)."}\n";
  my @files=(@{$r->{problem_scripts}},@{$r->{movies}}); for my $f (@files) { my $rel=join '/', $r->{topic},$r->{problem},$f; $s.="\\inputfile{$rel}\n" if $f =~ /\.mov\z/i; $s.="\\inputscript{$f}{$r->{problem}}{$rel}\n" if $f =~ /\.m\z/i }
  $s.="\\endgroup\\newpage\n";
 }
 $s.="\\chapter{Solutions}\n"; %topic_seen=();
 for my $r (@$records) { if (!$topic_seen{$r->{topic}}++) { $s.="\\topic{$r->{topic_title}}{$r->{topic}}\n" }
  my $sid='id:'._scope_id($collection,$r,'S'); my $sa=$unique_alias{$sid}//'';
  $s.="\\begingroup\n"._figtex($r->{figures}); $s.=$r->{solution_state} eq 'nonempty' ? "\\inputsolution{$r->{title}}{$r->{problem}}{$r->{solution}}{"._tex_escape_arg($sa)."}\n" : "\\inputnosolution{$r->{title}}{$r->{problem}}{$r->{solution_state}}{"._tex_escape_arg($sa)."}\n";
  for my $f (@{$r->{solution_scripts}}) { my $rel=join '/', $r->{topic},$r->{problem},$f; $s.="\\inputscript{$f}{$r->{problem}}{$rel}\n" }
  $s.="\\endgroup\\newpage\n";
 }
 return $s."\\end{document}\n";
}
sub _attachments {
 my ($root,$stage,$base,$archive,$records)=@_; my @map;
 for my $r (@$records) { for my $f (@{$r->{problem_scripts}},@{$r->{solution_scripts}},@{$r->{movies}}) { my $from=File::Spec->catfile($root,$base,$r->{topic},$r->{problem},$f); my $dest=File::Spec->catfile($stage,$archive,'Auxfiles',$r->{topic},$r->{problem},$f); _copy($from,$dest); (my $source=File::Spec->abs2rel($from,$root)) =~ s{\\}{/}g; (my $destination=File::Spec->abs2rel($dest,$stage)) =~ s{\\}{/}g; push @map,{source=>$source,destination=>$destination,filename=>$f,role=>($f =~ /\.mov\z/i||$f !~ /sol\.m\z/i?'problem':'solution'),sha256=>sha256_hex(_slurp($from))} } }
 return \@map;
}
sub _tex_key { my ($s)=@_; $s =~ s/\r\n?/\n/g; $s =~ s/[ \t\n]+/ /g; return $s }
sub _preflight_probrefs {
 my ($root,$base,$main)=@_; my ($topics,$records)=_scan_collection($root,$base,$main); my ($stable,$aliases)=_reference_model($base,$records);
 for my $r (@$records) { for my $f (grep { defined } ($r->{primary},$r->{solution})) { my $path=File::Spec->catfile($root,$base,$r->{topic},$r->{problem},$f); my $body=_tex_uncomment(_slurp($path)); while ($body =~ /\\probref\s*\{([^{}]*)\}/g) { my $key=decode('cp1252',_tex_key($1),FB_CROAK); next if $stable->{$key}; my $targets=$aliases->{$key}; _fail("ambiguous legacy \\probref '$key' in '$path'; use an id:Problems/.../P or /S reference") if $targets && keys(%$targets)>1; _fail("unresolved \\probref '$key' in '$path'") unless $targets && keys(%$targets)==1 } } }
 return 1;
}
sub _publish_geometry {
 my ($book)=@_; my $raw=File::Spec->catfile($book,'figure-geometry.raw'); return unless -e $raw;
 my $text=_slurp($raw); my @rows;
 for my $line (split /\n/,$text) { next unless $line =~ /^PMFIG\|/; $line =~ s/\r\z//; my @f=split /\|/,$line,-1; _fail("malformed figure geometry record in '$raw'") unless @f==17 && $f[0] eq 'PMFIG' && $f[16] eq 'END'; push @rows,\@f }
 my $tsv=join("\t",qw(scope token actual_filename original_width original_totalheight render_width render_totalheight linewidth heightlimit scaled original_image_totalheight render_image_totalheight caption_totalheight original_depth render_depth))."\n";
 for my $r (@rows) { $tsv.=join("\t",@$r[1..15])."\n" }
 _write(File::Spec->catfile($book,'figure-geometry.tsv'),$tsv);
 unlink $raw or _fail("cannot remove intermediate geometry file '$raw': $!");
}
sub _check_final_references {
 my ($book,$passes)=@_; my $log=File::Spec->catfile($book,"pdflatex-pass-$passes.log"); my $text=_slurp($log); $text =~ s/\r\n?/\n/g;
 my @findings;
 push @findings,'undefined reference' if $text =~ /LaTeX Warning:\s+Reference\b.*?\bundefined\b/s || $text =~ /LaTeX Warning:\s+There were undefined references\b/s;
 push @findings,'multiply defined label' if $text =~ /LaTeX Warning:\s+Label\b.*?multiply defined/s || $text =~ /LaTeX Warning:\s+There were multiply-defined labels\b/s;
 push @findings,'duplicate PDF destination' if $text =~ /destination with the same identifier/i;
 _fail("final TeX pass has ".join(', ',@findings)."; see retained log '$log'") if @findings;
}
sub _run_latex {
 my ($exe,$dir,$passes,$driver)=@_; for my $i (1..$passes) { my $log=File::Spec->catfile($dir,"pdflatex-pass-$i.log"); my $pid=fork(); _fail("cannot start pdflatex: $!") unless defined $pid; if (!$pid) { open STDOUT,'>',$log or die "log $log: $!"; open STDERR,'>&STDOUT' or die "redirect: $!"; chdir $dir or die "chdir $dir: $!"; exec {$exe} $exe,'-no-shell-escape','-halt-on-error','-interaction=nonstopmode',$driver; die "exec $exe: $!" }
  waitpid($pid,0); my $status=$?; if ($status != 0) { my $reason=($status == -1) ? "could not execute: $!" : (($status & 127) ? "was terminated by signal ".($status & 127) : "exited ".($status >> 8)); _fail("pdflatex pass $i $reason; see retained log '$log'") }
 }
}
sub _check_environment {
    my ($pdflatex) = @_;
    _fail("expected Perl 5.44.0, got $^V at '$^X'; install Perl 5.44.0 or activate it with perlbrew")
        unless $^V eq v5.44.0;
    print "Perl $^V ($^X)\n";

    my $exe = $pdflatex =~ m{/} ? _resolve_exec($pdflatex) : _find_exec($pdflatex);
    open my $version_fh, '-|', $exe, '--version'
        or _fail("cannot start '$exe --version': $!");
    my $version = do { local $/; <$version_fh> };
    close $version_fh or _fail("pdflatex --version failed for '$exe'");
    my ($first_line) = split /\r?\n/, $version // '';
    _fail("pdflatex --version returned no version for '$exe'")
        unless defined($first_line) && length($first_line);
    print "TeX $exe\n$first_line\n";

    my $kpsewhich = File::Spec->catfile(dirname($exe), 'kpsewhich');
    _fail("cannot find executable kpsewhich beside '$exe'; install a complete TeX distribution")
        unless -f $kpsewhich && -x $kpsewhich;
    for my $package (qw(geometry graphicx amssymb verbatim float amsmath hyperref)) {
        open my $package_fh, '-|', $kpsewhich, "$package.sty"
            or _fail("cannot start '$kpsewhich': $!");
        my $path = do { local $/; <$package_fh> };
        my $ok = close $package_fh;
        _fail("missing LaTeX package '$package.sty'; install it in the selected TeX distribution")
            unless $ok && defined($path) && $path =~ /\S/;
    }
    print "LaTeX packages available\n";
}
sub run {
 my (%opt)=@_; my $main=$opt{collection} eq 'main'; my $coll=$main?'Problems':'ProblemsNew'; my $archive=$main?'archive':'archivenew'; my $driver=$main?'Archive.tex':'ArchiveNew.tex'; my $header=$main?'ArchiveHeader.tex':'ArchiveNewHeader.tex'; my $pdf=$main?'Archive.pdf':'ArchiveNew.pdf'; my $argv=$opt{argv};
 my $output; my $root=$opt{default_root}; my $pdflatex='pdflatex'; my $generate=0; my $help; my $check=0;
 Configure(qw(no_auto_abbrev no_ignore_case)); my $ok=GetOptionsFromArray($argv,'output=s'=>\$output,'source-root=s'=>\$root,'pdflatex=s'=>\$pdflatex,'generate-only'=>\$generate,'help'=>\$help,'check'=>\$check);
 if (!$ok || @$argv) { print STDERR "Invalid arguments. Use --help.\n"; return 2 }
 if ($help) { my $script=$opt{collection} eq 'main' ? 'Archive.pl' : 'ArchiveNew.pl'; print "Usage: perl $script --output NEW_DIR [--source-root ROOT] [--pdflatex EXECUTABLE] [--generate-only]\n       perl $script --check [--source-root ROOT] [--pdflatex EXECUTABLE]\n"; return 0 }
 if ($check && (defined($output) || $generate)) { print STDERR "--check cannot be combined with --output or --generate-only.\n"; return 2 }
 if (!$check && (!defined $output || !length $output)) { print STDERR "--output NEW_DIR is required.\n"; return 2 }
 eval {
  $root=abs_path($root) or _fail("source root does not exist");
  my $out=_canonical_output($output,$root) unless $check;
  my $source_dir=File::Spec->catdir($root,$coll);
  my $templates=_template_dir($root,$main,$archive);
  _check_source_symlinks($source_dir,$templates,$header);
  _preflight_probrefs($root,$coll,$main);
  my ($topics,$records,$inventory)=_scan_collection($root,$coll,$main);
  if ($check) {
   _check_environment($pdflatex);
   for my $template ($header,'nosolution.tex') { _slurp(File::Spec->catfile($templates,$template)) }
   print "Source $root\n".scalar(@$records)." problems in $coll\nReady to generate the PDF.\n";
  } else {
   my $parent=dirname($out); _mkdir($parent);
   my $stage=tempdir('.problemarium-build-XXXXXX',DIR=>$parent,CLEANUP=>0);
   my $book=File::Spec->catdir($stage,$archive); _mkdir($book);
   my $link=File::Spec->catfile($stage,$coll); symlink($source_dir,$link) or _fail("cannot link read-only source '$source_dir' to '$link': $!");
   _copy(File::Spec->catfile($templates,$header),File::Spec->catfile($book,$header)); _copy(File::Spec->catfile($templates,'nosolution.tex'),File::Spec->catfile($book,'nosolution.tex'));
   my $attachments=_attachments($root,$stage,$coll,$archive,$records);
   my $header_text=decode('cp1252',_slurp(File::Spec->catfile($book,$header)),FB_CROAK);
   _write(File::Spec->catfile($book,$driver),encode('cp1252',$header_text._driver($coll,$records),FB_CROAK));
   _write(File::Spec->catfile($stage,'inventory.json'),encode_json({collection=>$coll,topics=>scalar(@$topics),problems=>scalar(@$records),inputs=>$inventory,attachments=>$attachments,reference_namespace=>'prob:id:<collection>/<topic>/<problem>/<P-or-S>',alias_policy=>'legacy display-title alias emitted only when unique in this book P+S candidate pool'}));
   if (!$generate) { my $path=$pdflatex =~ m{/} ? _resolve_exec($pdflatex) : _find_exec($pdflatex); _run_latex($path,$book,3,$driver); _check_final_references($book,3); _publish_geometry($book); my $p=File::Spec->catfile($book,$pdf); _fail("pdflatex reported success but PDF is missing or empty: '$p'") unless -s $p }
   rename($stage,$out) or _fail("cannot publish completed output '$out' from retained staging '$stage': $!");
   print "Built ".scalar(@$records)." problems in '$out'".($generate?" (generate-only)":"")."\n";
  }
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
 my @relative = File::Spec->splitdir(File::Spec->abs2rel($target, $source));
 return $target if @relative > 1 && $relative[0] eq 'builds';
 my $ancestor=$target; $ancestor=dirname($ancestor) while !-d $ancestor;
 my @source_stat=stat($source); _fail("cannot stat source root '$source'") unless @source_stat;
 while (1) { my @st=stat($ancestor); _fail("cannot stat output parent '$ancestor'") unless @st; _fail("output inside the source checkout must be below '$source/builds/'") if $st[0]==$source_stat[0] && $st[1]==$source_stat[1]; my $parent=dirname($ancestor); last if $parent eq $ancestor; $ancestor=$parent }
 return $target;
}
1;
