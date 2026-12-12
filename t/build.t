use strict;
use warnings;
use Test::More;
use File::Temp qw(tempdir);
use File::Path qw(make_path);
use File::Spec;
use Cwd qw(abs_path getcwd);
use JSON::PP qw(decode_json);
use Encode qw(encode);
use File::Find qw(find);
use Digest::SHA qw(sha256_hex);
use File::Copy qw(copy);

my $repo = abs_path(File::Spec->catdir(File::Spec->curdir));
my $perl = $^X;
my $tmp = tempdir('problemarium fixture with spaces ;XXXXXX', TMPDIR => 1, CLEANUP => 1);
my $root = File::Spec->catdir($tmp, 'source ; should-not-run');
my $output = File::Spec->catdir($tmp, 'first output');
make_path(File::Spec->catdir($root, 'Problems', '01-Topic', '002-Alpha'));
make_path(File::Spec->catdir($root, 'Problems', '01-Topic', '001-Zebra'));
make_path(File::Spec->catdir($root, 'Problems', 'xignored'));
open my $ordinary,'>',File::Spec->catfile($root,'Problems','ordinary.txt') or die $!; print {$ordinary} 'not a topic'; close $ordinary;
open my $f, '>', File::Spec->catfile($root,'Problems','01-Topic','001-Zebra','zebra.tex') or die $!;
print {$f} encode('cp1252', "% Zebra\x{00AE} title\n% \\fig{CommentOnlyMissing}\n\\% \\fig{Diagram}{width=1in}{fixture}\n\\\\% \\fig{EvenSlashCommentMissing}\n"); close $f;
open $f, '>', File::Spec->catfile($root,'Problems','01-Topic','001-Zebra','zEBra-sOLUTION.tex') or die $!;
print {$f} "A solution body.\n"; close $f;
open $f, '>', File::Spec->catfile($root,'Problems','01-Topic','001-Zebra','diagram.pdf') or die $!; print {$f} 'pdf'; close $f;
for my $name ('car.m','sol.m','carsol.m','xdebug.m','shared.mov') {
  open $f, '>', File::Spec->catfile($root,'Problems','01-Topic','001-Zebra',$name) or die $!;
  print {$f} "$name from zebra\n"; close $f;
}
for my $p ('002-Alpha') {
  my $stem = substr($p,4); make_path(File::Spec->catdir($root,'Problems','01-Topic',$p));
  open $f, '>', File::Spec->catfile($root,'Problems','01-Topic',$p,"$stem.tex") or die $!;
  print {$f} "% $stem title\n"; close $f;
  open $f, '>', File::Spec->catfile($root,'Problems','01-Topic',$p,'car.m') or die $!;
  print {$f} "car from $p\n"; close $f;
}
make_path(File::Spec->catdir($root,'archive'));
open $f, '>', File::Spec->catfile($root,'archive','ArchiveHeader.tex') or die $!; print {$f} "% header\n"; close $f;
open $f, '>', File::Spec->catfile($root,'archive','nosolution.tex') or die $!; print {$f} "No solution\n"; close $f;

sub invoke {
  my ($script,@args)=@_;
  my $code = system {$perl} $perl, File::Spec->catfile($repo,$script), @args;
  return $code == -1 ? 255 : $code >> 8;
}

sub tree_digest {
  my ($dir)=@_; my @rows;
  find({no_chdir=>1,wanted=>sub { return if $File::Find::name eq $dir; my $rel=File::Spec->abs2rel($File::Find::name,$dir); if (-f $File::Find::name) { open my $fh,'<:raw',$File::Find::name or die $!; local $/; push @rows,"$rel ".sha256_hex(<$fh>//'') } elsif (-d $File::Find::name) { push @rows,"$rel/" } }},$dir);
  return join "\n",sort @rows;
}
my $source_before_positive=tree_digest($root);
is(invoke('Archive.pl','--source-root',$root,'--output',$output,'--generate-only'),0,'generate-only public CLI accepts metacharacter source path');
is(tree_digest($root),$source_before_positive,'positive generation preserves complete source paths and bytes');
ok(-l File::Spec->catfile($output,'Problems'),'workspace links read-only source collection');
my $driver = do { local $/; open my $fh,'<',File::Spec->catfile($output,'archive','Archive.tex') or die $!; <$fh> };
like($driver,qr/\\inputproblem\{Zebra\xAE title\}\{001-Zebra\}\{zebra\.tex\}\{Zebra\xAE title\}/,'primary input carries exact selected filename and unique global alias');
like($driver,qr/\\inputsolution\{Zebra\xAE title\}\{001-Zebra\}\{zEBra-sOLUTION\.tex\}\{Zebra\xAE title Solution\}/,'case-folded solution carries exact selected filename and unique global alias');
like($driver,qr/pmfig:Diagram\\endcsname\{diagram\.pdf\}/,'case-folded figure maps to actual complete PDF filename');
unlike($driver,qr/CommentOnlyMissing|EvenSlashCommentMissing/,'comment-only and even-backslash commented figures are not required inputs');
like($driver,qr/pmfig:Diagram\\endcsname\{diagram\.pdf\}/,'escaped percent preserves active figure call after it');
unlike($driver,qr/xdebug\.m/,'x-prefixed attachment omitted');
like($driver,qr/\\inputscript\{carsol\.m\}/,'solution script appears in solutions portion');
unlike(substr($driver,0,index($driver,'\\chapter{Solutions}')),qr/carsol\.m|sol\.m/,'solution scripts do not leak into problem portion');
my $inv = decode_json(do { local $/; open my $fh,'<',File::Spec->catfile($output,'inventory.json') or die $!; <$fh> });
is($inv->{problems},2,'initial inventory includes the two preexisting problems');
is($inv->{inputs}[0]{source},'Problems/01-Topic/001-Zebra/zebra.tex','inventory primary source is workspace-relative and preserves the selected filename');
is($inv->{inputs}[0]{solution_state},'nonempty','selected written solution is classified as nonempty without a completeness claim');
is_deeply($inv->{inputs}[0]{references}{problem},'id:Problems/01-Topic/001-Zebra/P','inventory exposes the stable problem reference');
is_deeply($inv->{inputs}[0]{references}{solution},'id:Problems/01-Topic/001-Zebra/S','inventory exposes the stable solution reference');
is_deeply($inv->{inputs}[0]{references}{problem_aliases},[encode('cp1252',"Zebra\x{00AE} title")],'inventory exposes the unique legacy alias');
is($inv->{attachments}[0]{source},'Problems/01-Topic/001-Zebra/car.m','attachment source is workspace-relative');
like($inv->{attachments}[0]{destination},qr{^archive/Auxfiles/},'attachment destination names its published book directory');
is($inv->{attachments}[0]{filename},'car.m','attachment inventory preserves its exact filename');
is($inv->{attachments}[0]{sha256},sha256_hex("car.m from zebra\n"),'attachment inventory records the canonical source bytes');
is_deeply([map { $_->{problem} } @{$inv->{inputs}}],[qw(001-Zebra 002-Alpha)],'ordering preserves IDs despite reverse creation order');
for my $row (@{$inv->{inputs}}) {
  my ($filename) = $row->{source} =~ m{([^/]+)\z};
  like($driver,qr/\\inputproblem\{[^}]*\}\{\Q$row->{problem}\E\}\{\Q$filename\E\}\{[^}]*\}/,"driver consumes exact inventory primary filename for $row->{problem}");
  if ($row->{solution}) { my ($solution)= $row->{solution}=~m{([^/]+)\z}; like($driver,qr/\\inputsolution\{[^}]*\}\{\Q$row->{problem}\E\}\{\Q$solution\E\}\{[^}]*\}/,"driver consumes exact inventory solution filename for $row->{problem}") }
}
my $external_script = File::Spec->catfile($tmp, 'external fixture.m');
open my $external, '>', $external_script or die $!;
print {$external} "% attachment outside selected source\n";
close $external or die $!;
my $attachment_link = File::Spec->catfile($root, 'Problems', '01-Topic', '001-Zebra', 'linked.m');
my $topic_link = File::Spec->catfile($root, 'Problems', '03-Linked');
my $topic_target = File::Spec->catdir($root, 'Problems', '01-Topic');
my $template = File::Spec->catfile($root, 'archive', 'nosolution.tex');
my $external_template = File::Spec->catfile($tmp, 'external template.tex');

for my $case (
  ['attachment', $attachment_link, $external_script],
  ['topic', $topic_link, $topic_target],
  ['template', $template, $external_template],
) {
  my ($kind, $link, $target) = @$case;
  rename($link, $target) or die $! if $kind eq 'template';
  symlink($target, $link) or die $!;
  my $link_output = File::Spec->catdir($tmp, "linked $kind output");
  is(invoke('Archive.pl', '--source-root', $root, '--output', $link_output, '--generate-only'),
    1, "source $kind symlink is rejected");
  ok(!-e $link_output, "source $kind symlink publishes no output or attachments");
  unlink($link) or die $!;
  rename($target, $link) or die $! if $kind eq 'template';
}

my $books = File::Spec->catdir($root, 'books');
my $legacy_templates = File::Spec->catdir($root, 'archive');
my $main_templates = File::Spec->catdir($books, 'main');
make_path($books);
rename($legacy_templates, $main_templates) or die $!;
my $named_output = File::Spec->catdir($tmp, 'named books output');
is(invoke('Archive.pl', '--source-root', $root, '--output', $named_output, '--generate-only'),
  0, 'main templates are read from books/main');
my $named_driver = do {
  open my $fh, '<:raw', File::Spec->catfile($named_output, 'archive', 'Archive.tex') or die $!;
  local $/; <$fh>;
};
is($named_driver, $driver, 'renamed template location preserves the generated driver');
my $detached_books = File::Spec->catdir($tmp, 'detached books');
rename($books, $detached_books) or die $!;
symlink($detached_books, $books) or die $!;
my $linked_books_output = File::Spec->catdir($tmp, 'linked books output');
is(invoke('Archive.pl', '--source-root', $root, '--output', $linked_books_output, '--generate-only'),
  1, 'a symlinked books parent is rejected');
ok(!-e $linked_books_output, 'symlinked books parent publishes no output');
unlink($books) or die $!;
rename($detached_books, $books) or die $!;
rename($main_templates, $legacy_templates) or die $!;
rmdir($books) or die $!;

my $source_before_rejections=tree_digest($root);
my $inside=File::Spec->catdir($root,'Problems','01-Topic','004-Direct');
is(invoke('Archive.pl','--source-root',$root,'--output',$inside,'--generate-only'),1,'direct output beneath source is rejected');
ok(!-e $inside,'direct source output rejection creates no corpus path');
my $source_alias=File::Spec->catfile($tmp,'source alias'); symlink($root,$source_alias) or die $!;
my $alias_output=File::Spec->catdir($source_alias,'Problems','01-Topic','005-Alias');
is(invoke('Archive.pl','--source-root',$root,'--output',$alias_output,'--generate-only'),1,'symlink alias output into source is rejected');
ok(!-e File::Spec->catdir($root,'Problems','01-Topic','005-Alias'),'symlink source output rejection creates no corpus path');
my $lexical_output=File::Spec->catdir($root,'Problems','01-Topic','..','01-Topic','006-Lexical');
is(invoke('Archive.pl','--source-root',$root,'--output',$lexical_output,'--generate-only'),1,'lexical dot-dot output resolving inside source is rejected');
ok(!-e File::Spec->catdir($root,'Problems','01-Topic','006-Lexical'),'lexical source output rejection creates no corpus path');
my $alpha_tex=File::Spec->catfile($root,'Problems','01-Topic','002-Alpha','Alpha.tex');
open my $af,'<:raw',$alpha_tex or die $!; my $alpha_original=do { local $/; <$af> }; close $af;
my $alpha_pdf=File::Spec->catfile($root,'Problems','01-Topic','002-Alpha','alphaDiagram.PDF');
open $af,'>',$alpha_pdf or die $!; print {$af} 'pdf'; close $af;
for my $ending ([LF=>"\n","\n","\n"],[CRLF=>"\r\n","\r\n","\r\n"],[CR=>"\r","\r","\r"],[Mixed=>"\r\n","\r","\r"]) {
  my ($label,$title_nl,$comment_nl,$active_nl)=@$ending;
  open $af,'>:raw',$alpha_tex or die $!;
  print {$af} '% Alpha title'.$title_nl.'% \fig{CommentOnlyMissing}'.$comment_nl.'\\% \fig{AlphaDiagram}{width=1in}{fixture}'.$active_nl;
  close $af;
  my $line_output=File::Spec->catdir($tmp,"line-ending-$label");
  is(invoke('Archive.pl','--source-root',$root,'--output',$line_output,'--generate-only'),0,"$label comments ignored and escaped-percent active figure accepted");
  my $line_driver=do { local $/; open my $df,'<:raw',File::Spec->catfile($line_output,'archive','Archive.tex') or die $!; <$df> };
  like($line_driver,qr/\\inputproblem\{Alpha title\}\{002-Alpha\}\{Alpha\.tex\}/,"$label title is exactly the first logical line");
  like($line_driver,qr/pmfig:AlphaDiagram\\endcsname\{alphaDiagram\.PDF\}/,"$label active figure maps to exact available alias");
  open $af,'>:raw',$alpha_tex or die $!;
  print {$af} '% Alpha title'.$title_nl.'% comment ends at this logical newline'.$comment_nl.'\\fig{ActiveMissingLineEnding}{}{}'.$active_nl;
  close $af;
  is(invoke('Archive.pl','--source-root',$root,'--output',File::Spec->catdir($tmp,"line-ending-missing-$label"),'--generate-only'),1,"$label active missing figure after comment fails");
}
open $af,'>:raw',$alpha_tex or die $!; print {$af} $alpha_original; close $af; unlink $alpha_pdf or die $!;
is(tree_digest($root),$source_before_rejections,'source paths and bytes remain stable after the preserved-input cases and containment rejections');
my $normalized_out=File::Spec->catdir($root,'not-created-parent','..','..','normalized-outside-iteration03');
is(invoke('Archive.pl','--source-root',$root,'--output',$normalized_out,'--generate-only'),0,'normalized lexical path starting under source and resolving outside builds');
ok(-d File::Spec->catdir($tmp,'normalized-outside-iteration03'),'normalized outside output is published at its resolved destination');
ok(!-e File::Spec->catdir($root,'not-created-parent'),'normalized outside request creates no transient source path');
is(tree_digest($root),$source_before_rejections,'complete source path and content snapshot remains unchanged after normalized outside generation');
make_path(File::Spec->catdir($root,'Problems','01-Topic','003-Beta'));
open $f,'>',File::Spec->catfile($root,'Problems','01-Topic','003-Beta','Beta.tex') or die $!; print {$f} '% Beta title\n'; close $f;
my $after_add=File::Spec->catdir($tmp,'after append');
is(invoke('Archive.pl','--source-root',$root,'--output',$after_add,'--generate-only'),0,'adding a new numbered problem builds into another fresh workspace');
my $added=decode_json(do { local $/; open my $fh,'<',File::Spec->catfile($after_add,'inventory.json') or die $!; <$fh> });
is_deeply([map { $_->{problem} } @{$added->{inputs}}],[qw(001-Zebra 002-Alpha 003-Beta)],'adding 003 preserves existing IDs and appends in numeric order');
ok(-f File::Spec->catfile($output,'archive','Auxfiles','01-Topic','001-Zebra','car.m'),'ordinary script copied beside the PDF in nested attachment path');
ok(-f File::Spec->catfile($output,'archive','Auxfiles','01-Topic','001-Zebra','carsol.m'),'solution script copied beside the PDF in nested attachment path');
ok(-f File::Spec->catfile($output,'archive','Auxfiles','01-Topic','001-Zebra','shared.mov'),'movie copied beside the PDF in nested attachment path');
open $f,'>',File::Spec->catfile($output,'keep.bin'); print {$f} 'prior bytes'; close $f;
is(invoke('Archive.pl','--source-root',$root,'--output',$output,'--generate-only'),1,'existing successful workspace is refused');
open my $keep,'<',File::Spec->catfile($output,'keep.bin') or die $!; is(<$keep>,'prior bytes','refusal preserves prior successful output bytes'); close $keep;
ok(!-e File::Spec->catfile($tmp,'should-not-run'),'shell metacharacters in source path do not execute a command');

# The staged public entrypoint uses unnumbered names and the same role policy.
make_path(File::Spec->catdir($root,'ProblemsNew','New','Car'),File::Spec->catdir($root,'ProblemsNew','New','Other'),File::Spec->catdir($root,'archivenew'));
open $f,'>',File::Spec->catfile($root,'archivenew','ArchiveNewHeader.tex') or die $!; print {$f} "% header\n"; close $f;
open $f,'>',File::Spec->catfile($root,'archivenew','nosolution.tex') or die $!; print {$f} "No solution\n"; close $f;
for my $p (qw(Car Other)) {
  open $f,'>',File::Spec->catfile($root,'ProblemsNew','New',$p,"$p.tex") or die $!;
  print {$f} "% $p title\n"; close $f;
  for my $n ('car.m','sol.m','carsol.m','xdebug.m') {
    open $f,'>',File::Spec->catfile($root,'ProblemsNew','New',$p,$n) or die $!;
    print {$f} "$p:$n\n"; close $f;
  }
}
my $staged_output=File::Spec->catdir($tmp,'staged output');
is(invoke('ArchiveNew.pl','--source-root',$root,'--output',$staged_output,'--generate-only'),0,'staged public CLI builds unnumbered fixture');
my $staged_driver=do { local $/; open my $fh,'<',File::Spec->catfile($staged_output,'archivenew','ArchiveNew.tex') or die $!; <$fh> };
unlike(substr($staged_driver,0,index($staged_driver,'\\chapter{Solutions}')),qr/carsol\.m|sol\.m/,'staged solution scripts are absent from problem portion');
like(substr($staged_driver,index($staged_driver,'\\chapter{Solutions}')),qr/carsol\.m/,'staged solution scripts appear in solutions portion');
my $car_one=File::Spec->catfile($staged_output,'archivenew','Auxfiles','New','Car','car.m');
my $car_two=File::Spec->catfile($staged_output,'archivenew','Auxfiles','New','Other','car.m');
open my $c1,'<',$car_one or die $!; my $b1=<$c1>; close $c1;
open my $c2,'<',$car_two or die $!; my $b2=<$c2>; close $c2;
isnt($b1,$b2,'same attachment basename in separate problems retains distinct bytes');
my $staged_inv=decode_json(do { local $/; open my $fh,'<',File::Spec->catfile($staged_output,'inventory.json') or die $!; <$fh> });
is($staged_inv->{problems},2,'staged inventory counts both fixture problems');
ok(!grep({ !-f File::Spec->catfile($staged_output,$_->{destination}) } @{$staged_inv->{attachments}}),'published attachment inventory destinations remain valid workspace-relative paths');

my $badroot = File::Spec->catdir($tmp,'missing primary');
make_path(File::Spec->catdir($badroot,'Problems','01-Topic','001-Missing'),File::Spec->catdir($badroot,'archive'));
open $f,'>',File::Spec->catfile($badroot,'archive','ArchiveHeader.tex'); print {$f} '% header'; close $f;
open $f,'>',File::Spec->catfile($badroot,'archive','nosolution.tex'); print {$f} 'none'; close $f;
is(invoke('Archive.pl','--source-root',$badroot,'--output',File::Spec->catdir($tmp,'bad-output'),'--generate-only'),1,'missing required primary fails before publication');

my $unreadable_primary_root=File::Spec->catdir($tmp,'unreadable primary source');
my $unreadable_primary=File::Spec->catdir($unreadable_primary_root,'Problems','01-Topic','001-Read');
make_path($unreadable_primary,File::Spec->catdir($unreadable_primary_root,'archive'));
for my $name ('ArchiveHeader.tex','nosolution.tex') { open $f,'>',File::Spec->catfile($unreadable_primary_root,'archive',$name) or die $!; print {$f} '% file'; close $f }
my $bad_primary=File::Spec->catfile($unreadable_primary,'Read.tex'); open $f,'>',$bad_primary or die $!; print {$f} "% title\n"; close $f; chmod 0000,$bad_primary;
is(invoke('Archive.pl','--source-root',$unreadable_primary_root,'--output',File::Spec->catdir($tmp,'unreadable-primary-output'),'--generate-only'),1,'unreadable primary input fails before publication');
chmod 0644,$bad_primary;

my $unreadable_root=File::Spec->catdir($tmp,'unreadable attachment source');
my $unreadable_problem=File::Spec->catdir($unreadable_root,'Problems','01-Topic','001-Read');
make_path($unreadable_problem,File::Spec->catdir($unreadable_root,'archive'));
for my $name ('ArchiveHeader.tex','nosolution.tex') { open $f,'>',File::Spec->catfile($unreadable_root,'archive',$name) or die $!; print {$f} '% file'; close $f }
open $f,'>',File::Spec->catfile($unreadable_problem,'Read.tex') or die $!; print {$f} "% title\n"; close $f;
my $unreadable_attachment=File::Spec->catfile($unreadable_problem,'data.m');
open $f,'>',$unreadable_attachment or die $!; print {$f} 'attachment'; close $f; chmod 0000,$unreadable_attachment;
is(invoke('Archive.pl','--source-root',$unreadable_root,'--output',File::Spec->catdir($tmp,'copy-failure'),'--generate-only'),1,'unreadable attachment copy fails before publication');
chmod 0644,$unreadable_attachment;

my $blocked_parent=File::Spec->catdir($tmp,'blocked-parent'); make_path($blocked_parent); chmod 0555,$blocked_parent;
is(invoke('Archive.pl','--source-root',$root,'--output',File::Spec->catdir($blocked_parent,'output'),'--generate-only'),1,'blocked output parent fails safely');
chmod 0755,$blocked_parent;

my $duplicate_root=File::Spec->catdir($tmp,'duplicate numeric ids');
make_path(File::Spec->catdir($duplicate_root,'Problems','01-Topic','001-First'),File::Spec->catdir($duplicate_root,'Problems','01-Topic','001-Second'),File::Spec->catdir($duplicate_root,'archive'));
for my $name ('ArchiveHeader.tex','nosolution.tex') { open $f,'>',File::Spec->catfile($duplicate_root,'archive',$name) or die $!; print {$f} '% file'; close $f }
for my $name ('First','Second') { open $f,'>',File::Spec->catfile($duplicate_root,'Problems','01-Topic',"001-$name","$name.tex") or die $!; print {$f} "% title\\n"; close $f }
is(invoke('Archive.pl','--source-root',$duplicate_root,'--output',File::Spec->catdir($tmp,'duplicate-output'),'--generate-only'),1,'duplicate numeric IDs fail before publication');

my $child = File::Spec->catfile($tmp,'fake pdflatex');
my $child_target=File::Spec->catfile($tmp,'fake-pdflatex-runner');
open $f,'>',$child_target or die $!;
print {$f} <<'SH';
#!/bin/sh
name=${0##*/}
[ "$name" = "fake pdflatex" ] || exit 17
touch relative-executable-ran
exit 9
SH
close $f; chmod 0755,$child_target;
symlink($child_target,$child) or die $!;
my $missing_tool=File::Spec->catdir($tmp,'missing tool');
is(invoke('Archive.pl','--source-root',$root,'--output',$missing_tool,'--pdflatex','problemarium-no-such-pdflatex'),1,'missing TeX executable fails safely');
ok(!-e $missing_tool,'missing TeX executable does not publish output');
my $failed = File::Spec->catdir($tmp,'failed render');
is(invoke('Archive.pl','--source-root',$root,'--output',$failed,'--pdflatex',$child),1,'nonzero TeX child status propagates');
ok(!-e $failed,'failed render is not published');
my $start=getcwd(); chdir $tmp or die $!;
my $relative_failed=File::Spec->catdir($tmp,'relative executable render');
is(invoke('Archive.pl','--source-root',$root,'--output',$relative_failed,'--pdflatex','./fake pdflatex'),1,'relative executable path with spaces resolves before child chdir');
chdir $start or die $!;
my @relative_marks=glob(File::Spec->catfile($tmp,'.problemarium-build-*','archive','relative-executable-ran'));
ok(@relative_marks,'relative pdflatex executable actually ran from the staged book directory');
my @staging = glob(File::Spec->catfile($tmp,'.problemarium-build-*'));
ok(@staging >= 1,'failed staging is retained for diagnosis');

# Exercise full case-preserved TeX filenames through each real maintained header.
my @tex_case=qw(tex teX tEx tEX Tex TeX TEx TEX);
my @pdf_case=qw(pdf pdF pDf pDF Pdf PdF PDf PDF);
my $matrix_root=File::Spec->catdir($tmp,'reader matrix source');
my $figure_fixture=File::Spec->catfile($repo,'Problems','04-Mechanical-Systems','018-MKB2-Freq-Response','bode.pdf');
ok(-s $figure_fixture,'real PDF fixture asset is available');
for my $kind (qw(main staged)) {
  my $collection=$kind eq 'main' ? 'Problems' : 'ProblemsNew';
  my $archive=$kind eq 'main' ? 'archive' : 'archivenew';
  my $header=$kind eq 'main' ? 'ArchiveHeader.tex' : 'ArchiveNewHeader.tex';
  my $wrapper=$kind eq 'main' ? 'Archive.pl' : 'ArchiveNew.pl';
  make_path(File::Spec->catdir($matrix_root,$archive));
  for my $file ($header,'nosolution.tex') { ok(copy(File::Spec->catfile($repo,'books',$kind,$file),File::Spec->catfile($matrix_root,$archive,$file)),"copied maintained $kind $file") }
  my $topic=$kind eq 'main' ? '01-Format-Matrix' : 'Format-Matrix';
  for my $i (0..7) {
    my $n=$i+1; my $stem=sprintf('Case%02d',$n); my $problem=$kind eq 'main' ? sprintf('%03d-%s',$n,$stem) : $stem;
    my $dir=File::Spec->catdir($matrix_root,$collection,$topic,$problem); make_path($dir);
    my $primary=lc($stem).'.'.$tex_case[$i];
    my $solution=uc($stem).'-sOLUTION.'.$tex_case[($i+1)%8];
    my $figure='somefigure.'.$pdf_case[$i];
    for my $entry ([$primary,"% Matrix $n title\n\\fig{SomeFigure}{width=0.1in}{matrix figure}\n"],[$solution,"% Matrix solution\n\\fig{SomeFigure}{width=0.1in}{matrix solution figure}\n"]) {
      open my $fh,'>:raw',File::Spec->catfile($dir,$entry->[0]) or die $!; print {$fh} $entry->[1] or die $!; close $fh or die $!;
    }
    ok(copy($figure_fixture,File::Spec->catfile($dir,$figure)),"copied valid matrix PDF $figure");
  }
  my $named_templates=File::Spec->catdir($matrix_root,'books',$kind);
  make_path(File::Spec->catdir($matrix_root,'books'));
  rename(File::Spec->catdir($matrix_root,$archive),$named_templates) or die $!;
  my $matrix_output=File::Spec->catdir($matrix_root,'builds',"reader matrix $kind output");
  is(invoke($wrapper,'--source-root',$matrix_root,'--output',$matrix_output),0,"real $kind builder and TeX render all extension-case variants");
  my $pdf=$kind eq 'main' ? File::Spec->catfile($matrix_output,'archive','Archive.pdf') : File::Spec->catfile($matrix_output,'archivenew','ArchiveNew.pdf');
  ok(-s $pdf,"real $kind extension matrix PDF exists");
  my $driver_path=$kind eq 'main' ? File::Spec->catfile($matrix_output,'archive','Archive.tex') : File::Spec->catfile($matrix_output,'archivenew','ArchiveNew.tex');
  my $matrix_driver=do { local $/; open my $dh,'<:raw',$driver_path or die $!; <$dh> };
  my $matrix_inventory=decode_json(do { local $/; open my $ih,'<:raw',File::Spec->catfile($matrix_output,'inventory.json') or die $!; <$ih> });
  is($matrix_inventory->{problems},8,"$kind inventory covers all eight extension variants");
  for my $row (@{$matrix_inventory->{inputs}}) {
    my ($primary_name)=$row->{source}=~m{([^/]+)\z};
    my $problem_pattern=quotemeta($row->{problem}); my $primary_pattern=quotemeta($primary_name);
    ok($matrix_driver =~ /\\inputproblem\{[^}]*\}\{$problem_pattern\}\{$primary_pattern\}/,"$kind driver carries exact primary filename $primary_name");
    my ($solution_name)=$row->{solution}=~m{([^/]+)\z}; my $solution_pattern=quotemeta($solution_name);
    ok($matrix_driver =~ /\\inputsolution\{[^}]*\}\{$problem_pattern\}\{$solution_pattern\}/,"$kind driver carries exact solution filename $solution_name");
    my $index=$kind eq 'main' ? (substr($row->{problem},0,3)-1) : (substr($row->{problem},4,2)-1);
    is($row->{figures}{SomeFigure},'somefigure.'.$pdf_case[$index],"$kind full figure filename is inventoried for $row->{problem}");
  }
}

my $builds_dir = File::Spec->catdir($root, 'builds');
make_path($builds_dir);
my $corpus_before_local_build = tree_digest(File::Spec->catdir($root, 'Problems'));
my $local_output = File::Spec->catdir($builds_dir, 'local build');
my $build_start = getcwd();
chdir $root or die $!;
is(invoke('Archive.pl', '--source-root', $root, '--output',
    File::Spec->catdir('builds', 'local build'), '--generate-only'),
  0, 'relative output under checkout builds directory succeeds');
chdir $build_start or die $!;
ok(-f File::Spec->catfile($local_output, 'inventory.json'),
  'local build publishes its inventory under builds');
is(tree_digest(File::Spec->catdir($root, 'Problems')), $corpus_before_local_build,
  'local build preserves all teaching source paths and bytes');
is(invoke('Archive.pl', '--source-root', $root, '--output', $local_output, '--generate-only'),
  1, 'existing local build is refused');

my $prefix_output = File::Spec->catdir($root, 'builds-other', 'new output');
is(invoke('Archive.pl', '--source-root', $root, '--output', $prefix_output, '--generate-only'),
  1, 'a similarly named directory inside the source tree is rejected');
ok(!-e File::Spec->catdir($root, 'builds-other'),
  'rejected output creates no similarly named source directory');

my $escape_output = File::Spec->catdir($builds_dir, '..', 'Problems', '01-Topic', '004-Escape');
is(invoke('Archive.pl', '--source-root', $root, '--output', $escape_output, '--generate-only'),
  1, 'dot-dot escape from builds into teaching sources is rejected');
ok(!-e File::Spec->catdir($root, 'Problems', '01-Topic', '004-Escape'),
  'dot-dot rejection creates no teaching path');

my $detached_builds = File::Spec->catdir($tmp, 'detached builds');
rename($builds_dir, $detached_builds) or die $!;
symlink(File::Spec->catdir($root, 'Problems'), $builds_dir) or die $!;
my $linked_output = File::Spec->catdir($builds_dir, '01-Topic', '004-Linked-Escape');
is(invoke('Archive.pl', '--source-root', $root, '--output', $linked_output, '--generate-only'),
  1, 'builds symlink into teaching sources is rejected');
ok(!-e File::Spec->catdir($root, 'Problems', '01-Topic', '004-Linked-Escape'),
  'builds symlink rejection creates no teaching path');
unlink($builds_dir) or die $!;
rename($detached_builds, $builds_dir) or die $!;

done_testing();
