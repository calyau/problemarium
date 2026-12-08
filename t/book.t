use strict;
use warnings;
use Test::More;
use File::Temp qw(tempdir);
use File::Path qw(make_path);
use File::Spec;
use Cwd qw(abs_path);
use File::Copy qw(copy);
use JSON::PP qw(decode_json);
use Digest::SHA qw(sha256_hex);

my $repo=abs_path(File::Spec->curdir);
my $tmp=tempdir('problemarium book fixture ;XXXXXX',TMPDIR=>1,CLEANUP=>1);
my $root=File::Spec->catdir($tmp,'source with spaces');
my $output=File::Spec->catdir($tmp,'rendered book');
for my $name ('ArchiveHeader.tex','nosolution.tex') {
  make_path(File::Spec->catdir($root,'archive'));
  ok(copy(File::Spec->catfile($repo,'books','main',$name),File::Spec->catfile($root,'archive',$name)),"copy maintained $name");
}
my $figure_source=File::Spec->catfile($repo,'Problems','04-Mechanical-Systems','018-MKB2-Freq-Response','bode.pdf');
ok(-s $figure_source,'actual PDF fixture asset is available');
for my $id (qw(001-First 002-Second 003-Absent)) {
  make_path(File::Spec->catdir($root,'Problems','01-Topic',$id));
}
sub write_file {
  my ($path,$bytes)=@_; open my $fh,'>:raw',$path or die "open $path: $!";
  print {$fh} $bytes or die "write $path: $!"; close $fh or die "close $path: $!";
}
my $first=File::Spec->catfile($root,'Problems','01-Topic','001-First','First.tex');
write_file($first,<<'TEX');
% Repeated title
\begin{equation} a=b \label{shared} \end{equation}
FIRST-P-REFERENCE-BEGIN \eqref{shared} FIRST-P-REFERENCE-END; the starred forms are \ref*{shared} and page \pageref*{shared}, and the name is \nameref{shared}.
\label{under
damped }
The spaced key is \ref{under damped }.
Stable problem: \probref{id:Problems/01-Topic/002-Second/P}.
Direct stable label ref: \ref{prob:id:Problems/01-Topic/002-Second/P}.
Stable solution: \probref{id:Problems/01-Topic/001-First/S}.
Unique alias: \probref{Third title}.
Direct unique problem alias: \ref{prob:Third title}.
Direct unique solution alias: \ref{prob:Third title Solution}.
\fig{wide}{width=6.5in}{A deliberately long caption that checks that caption height is included in the page fit calculation and is reused once.}
\fig{rotated}{angle=90,origin=c,width=6.5in}{A rotated caller image.}
TEX
my $second=File::Spec->catfile($root,'Problems','01-Topic','002-Second','Second.tex');
write_file($second,"% Repeated title\n\\setcounter{equation}{1}\\begin{equation} c=d \\label{shared} \\end{equation}\nSECOND-P-REFERENCE-BEGIN \\eqref{shared} SECOND-P-REFERENCE-END.\n");
my $absent=File::Spec->catfile($root,'Problems','01-Topic','003-Absent','Absent.tex');
write_file($absent,"% Third title\nNo written solution file exists.\n");
write_file(File::Spec->catfile($root,'Problems','01-Topic','001-First','First-Solution.tex'),"% Repeated title solution\n\\setcounter{equation}{2}\\begin{equation} e=f \\label{shared} \\end{equation}\nFIRST-S-REFERENCE-BEGIN \\eqref{shared} FIRST-S-REFERENCE-END.\n");
write_file(File::Spec->catfile($root,'Problems','01-Topic','002-Second','Second-Solution.tex'),"The solution for this problem is not available.\n");
write_file(File::Spec->catfile($root,'Problems','01-Topic','002-Second','SecondSol.m'),"disp('placeholder-associated script')\n");
write_file(File::Spec->catfile($root,'Problems','01-Topic','003-Absent','AbsentSol.m'),"disp('absent-associated script')\n");
for my $name (qw(wide.pdf rotated.pdf)) { ok(copy($figure_source,File::Spec->catfile($root,'Problems','01-Topic','001-First',$name)),"copy $name fixture") }
write_file(File::Spec->catfile($root,'Problems','01-Topic','001-First','download.m'),"disp('download')\n");

sub invoke {
  my ($script,@args)=@_; my $status=system {$^X} $^X,File::Spec->catfile($repo,$script),@args;
  return $status == -1 ? 255 : $status >> 8;
}
is(invoke('Archive.pl','--source-root',$root,'--output',$output),0,'real maintained main builder renders the focused reference and fit fixture');
my $inv=decode_json(do { local $/; open my $fh,'<:raw',File::Spec->catfile($output,'inventory.json') or die $!; <$fh> });
is($inv->{problems},3,'fixture inventory includes all three problems');
is_deeply([map { $_->{solution_state} } @{$inv->{inputs}}],[qw(nonempty placeholder absent)],'inventory preserves nonempty, placeholder, and absent as separate states');
is($inv->{inputs}[0]{references}{problem},'id:Problems/01-Topic/001-First/P','first stable problem id is inventoried');
is($inv->{inputs}[0]{references}{solution},'id:Problems/01-Topic/001-First/S','first stable solution id is inventoried');
is_deeply($inv->{inputs}[0]{references}{problem_aliases},[],'duplicate display title has no unqualified problem alias');
is_deeply($inv->{inputs}[1]{references}{solution_aliases},[],'duplicate solution display title has no unqualified solution alias');
is_deeply($inv->{inputs}[2]{references}{problem_aliases},['Third title'],'unique legacy alias remains available');
my $driver=do { local $/; open my $fh,'<:raw',File::Spec->catfile($output,'archive','Archive.tex') or die $!; <$fh> };
like($driver,qr/\\pmDeclareAmbiguous\{Repeated title\}/,'driver marks ambiguous problem alias for hard failure');
like($driver,qr/\\pmDeclareAmbiguous\{Repeated title Solution\}/,'driver marks ambiguous solution alias for hard failure');
like($driver,qr/\\inputnosolution\{Repeated title\}\{002-Second\}\{placeholder\}\{\}/,'ambiguous placeholder alias is suppressed');
like($driver,qr/\\inputnosolution\{Third title\}\{003-Absent\}\{absent\}\{Third title Solution\}/,'absent solution keeps its unique global alias');
like($driver,qr/\\inputproblem\{Third title\}\{003-Absent\}\{Absent\.tex\}\{Third title\}/,'unique problem alias is passed to its heading');
like(substr($driver,index($driver,'\\chapter{Solutions}')),qr/\\inputscript\{SecondSol\.m\}/,'placeholder solution retains its solution script listing');
like(substr($driver,index($driver,'\\chapter{Solutions}')),qr/\\inputscript\{AbsentSol\.m\}/,'absent solution retains its solution script listing');
my $render_header=do { local $/; open my $hh,'<:raw',File::Spec->catfile($output,'archive','ArchiveHeader.tex') or die $!; <$hh> };
like($render_header,qr/\\href\{Auxfiles\/\#3\}/,'PDF action is relative to the PDF parent');
my $download=File::Spec->catfile($output,'archive','Auxfiles','01-Topic','001-First','download.m');
ok(-f $download,'download exists beside the PDF under archive/Auxfiles');
my ($attachment)=grep { $_->{filename} eq 'download.m' } @{$inv->{attachments}};
is($attachment->{destination},'archive/Auxfiles/01-Topic/001-First/download.m','inventory destination is rooted at the exported workspace');
is(sha256_hex(do { local $/; open my $af,'<:raw',$download or die $!; <$af> }),$attachment->{sha256},'exported attachment bytes match the inventory digest');

my $aux=do { local $/; open my $fh,'<:raw',File::Spec->catfile($output,'archive','Archive.aux') or die $!; <$fh> };
like($aux,qr/\\newlabel\{prob:Third title\}/,'unique problem alias is a real global TeX label');
like($aux,qr/\\newlabel\{prob:Third title Solution\}/,'unique solution alias is a real global TeX label');
sub label_location {
  my ($text,$key)=@_; my ($line)=$text =~ /^\\newlabel\{\Q$key\E\}(.*)$/m; return unless defined $line;
  my ($number,$page,$anchor)=$line =~ /^\{\{([^}]*)\}\{([^}]*)\}\{[^}]*\}\{([^}]*)\}/;
  return unless defined $anchor; return [$number,$page,$anchor];
}
is_deeply(label_location($aux,'prob:Third title'),label_location($aux,'prob:id:Problems/01-Topic/003-Absent/P'),'direct legacy problem alias shares its stable heading destination');
is_deeply(label_location($aux,'prob:Third title Solution'),label_location($aux,'prob:id:Problems/01-Topic/003-Absent/S'),'direct unavailable-solution alias shares its stable heading destination');
my $first_eq=label_location($aux,'pm:Problems/01-Topic/001-First/P:shared');
my $second_eq=label_location($aux,'pm:Problems/01-Topic/002-Second/P:shared');
my $solution_eq=label_location($aux,'pm:Problems/01-Topic/001-First/S:shared');
is($first_eq->[0],'1','first P equation aux value is 1');
is($second_eq->[0],'2','second P equation aux value is 2');
is($solution_eq->[0],'3','first S equation aux value is 3');
isnt($first_eq->[2],$second_eq->[2],'different P equations have distinct PDF anchors');
isnt($first_eq->[2],$solution_eq->[2],'P and S equations have distinct PDF anchors');
for my $id (qw(001-First 002-Second 003-Absent)) {
  like($aux,qr/\\newlabel\{prob:id:Problems\/01-Topic\/\Q$id\E\/P\}/,"stable P anchor exists for $id");
  like($aux,qr/\\newlabel\{prob:id:Problems\/01-Topic\/\Q$id\E\/S\}/,"stable S anchor exists for $id");
}
like($aux,qr/\\newlabel\{pm:Problems\/01-Topic\/001-First\/P:shared\}/,'ordinary AMS equation label is scoped to first P role');
like($aux,qr/\\newlabel\{pm:Problems\/01-Topic\/002-Second\/P:shared\}/,'reused equation label is scoped to second P role');
like($aux,qr/\\newlabel\{pm:Problems\/01-Topic\/001-First\/S:shared\}/,'reused equation label is scoped separately to S role');
like($aux,qr/\\newlabel\{pm:Problems\/01-Topic\/001-First\/P:under damped \}/,'ordinary label retains TeX-normalized significant space');
my $pdf_text_path=File::Spec->catfile($tmp,'rendered book text.txt');
my $pdftotext_status=system('pdftotext','-layout',File::Spec->catfile($output,'archive','Archive.pdf'),$pdf_text_path);
is($pdftotext_status,0,'Poppler pdftotext successfully reads the rendered reference fixture');
my $pdf_text=do { local $/; open my $fh,'<:raw',$pdf_text_path or die $!; <$fh> };
$pdf_text =~ s/\s+/ /g;
like($pdf_text,qr/FIRST-P-REFERENCE-BEGIN \(1\) FIRST-P-REFERENCE-END/,'rendered first P reference prints 1');
like($pdf_text,qr/SECOND-P-REFERENCE-BEGIN \(2\) SECOND-P-REFERENCE-END/,'rendered second P reference prints 2');
like($pdf_text,qr/FIRST-S-REFERENCE-BEGIN \(3\) FIRST-S-REFERENCE-END/,'rendered first S reference prints 3');
like($pdf_text,qr/No written solution is available in the selected archive file; it is an unfilled placeholder\./,'rendered placeholder state uses truthful unfilled wording');
like($pdf_text,qr/No written solution is included in this archive\./,'rendered absent state has its distinct message');
unlike($pdf_text,qr/the source contains the placeholder statement/,'rendered book does not claim placeholder text is in source');
for my $pattern (qr/FIRST-P-REFERENCE-BEGIN \(1\) FIRST-P-REFERENCE-END/,qr/SECOND-P-REFERENCE-BEGIN \(2\) SECOND-P-REFERENCE-END/,qr/FIRST-S-REFERENCE-BEGIN \(3\) FIRST-S-REFERENCE-END/) {
  my ($excerpt)=$pdf_text =~ /($pattern)/; diag("Poppler extracted reference proof: $excerpt");
}
is(scalar(()=$aux=~/\\contentsline \{figure\}/g),2,'caption is typeset once per actual figure call');
my $log=do { local $/; open my $fh,'<:raw',File::Spec->catfile($output,'archive','pdflatex-pass-3.log') or die $!; <$fh> };
unlike($log,qr/LaTeX Warning: Reference|multiply defined|destination with the same identifier/,'third TeX pass has no unresolved refs or duplicate labels/destinations');

my $geometry=do { local $/; open my $fh,'<:raw',File::Spec->catfile($output,'archive','figure-geometry.tsv') or die $!; <$fh> };
my @g=split /\n/,$geometry; my @columns=split /\t/,shift @g;
is_deeply(\@columns,[qw(scope token actual_filename original_width original_totalheight render_width render_totalheight linewidth heightlimit scaled original_image_totalheight render_image_totalheight caption_totalheight original_depth render_depth)],'geometry TSV has documented complete-box and image dimensions');
is(scalar @g,2,'geometry TSV accounts for both actual figure calls');
my @rows=map { [split /\t/] } @g;
my %row=map { $_->[1]=>$_ } @rows;
is($row{wide}[9],'yes','oversized wide image is reduced');
is($row{rotated}[9],'yes','nonzero caller rotation is measured and reduced');
sub points { my ($s)=@_; $s =~ /^([0-9.]+)pt$/ or die "unexpected dimension '$s'"; return 0+$1 }
cmp_ok(points($row{rotated}[13]),'>',0,'center-origin rotation produces measured nonzero original depth');
cmp_ok(points($row{rotated}[14]),'>',0,'rendered rotation retains measured nonzero depth');
for my $r (@rows) {
  cmp_ok(points($r->[5]),'<=' ,points($r->[7])+0.0001,'rendered image width stays inside line width');
  cmp_ok(points($r->[6]),'<=' ,points($r->[8])+0.0001,'complete image-plus-caption height stays inside page reserve');
  my $aspect_before=points($r->[3])/points($r->[10]);
  my $aspect_after=points($r->[5])/points($r->[11]);
  cmp_ok(abs($aspect_before-$aspect_after),'<',0.002,'fit preserves the rotated graphic aspect ratio');
}
my $relocated=File::Spec->catdir($tmp,'relocated bundle '.chr(0x394));
ok(rename($output,$relocated),'bundle moves to a Unicode and space-containing parent');
ok(-s File::Spec->catfile($relocated,'archive','Archive.pdf'),'PDF remains present after bundle relocation');
ok(-s File::Spec->catfile($relocated,'archive','Auxfiles','01-Topic','001-First','download.m'),'PDF-relative Auxfiles target remains beside relocated PDF');

my $before=do { local $/; open my $fh,'<:raw',$first or die $!; <$fh> };
write_file($first,$before."\\probref{Repeated title}\n");
my $ambiguous_out=File::Spec->catdir($tmp,'ambiguous reference output');
is(invoke('Archive.pl','--source-root',$root,'--output',$ambiguous_out,'--generate-only'),1,'active ambiguous legacy problem reference fails preflight');
ok(!-e $ambiguous_out,'ambiguous reference failure publishes no output');
write_file($first,$before."\\probref{Repeated title Solution}\n");
my $ambiguous_solution_out=File::Spec->catdir($tmp,'ambiguous solution reference output');
is(invoke('Archive.pl','--source-root',$root,'--output',$ambiguous_solution_out,'--generate-only'),1,'active ambiguous legacy solution reference fails preflight');
ok(!-e $ambiguous_solution_out,'ambiguous solution reference failure publishes no output');
write_file($first,$before);
write_file($first,$before."\\probref{Not a selected title}\n");
my $unknown_out=File::Spec->catdir($tmp,'unknown reference output');
is(invoke('Archive.pl','--source-root',$root,'--output',$unknown_out,'--generate-only'),1,'active missing legacy problem reference fails preflight');
ok(!-e $unknown_out,'missing reference failure publishes no output');
write_file($first,$before."\\ref{missing-ordinary-label}\n");
my $undefined_out=File::Spec->catdir($tmp,'undefined ordinary reference output');
is(invoke('Archive.pl','--source-root',$root,'--output',$undefined_out),1,'ordinary undefined ref after three TeX passes fails publication');
ok(!-e $undefined_out,'final-pass reference diagnostic publishes no PDF workspace');

my $no_fig_root=File::Spec->catdir($tmp,'figureless source');
my $no_fig_problem=File::Spec->catdir($no_fig_root,'Problems','01-Text','001-Text');
make_path(File::Spec->catdir($no_fig_root,'archive'),$no_fig_problem);
for my $name ('ArchiveHeader.tex','nosolution.tex') {
  ok(copy(File::Spec->catfile($repo,'books','main',$name),File::Spec->catfile($no_fig_root,'archive',$name)),"copy $name for figureless build");
}
my $text_only=File::Spec->catfile($no_fig_problem,'Text.tex');
write_file($text_only,"% Text only\nA valid problem without any figures.\n");
my $source_before=sha256_hex(do { local $/; open my $fh,'<:raw',$text_only or die $!; <$fh> });
my $no_fig_out=File::Spec->catdir($tmp,'figureless output');
is(invoke('Archive.pl','--source-root',$no_fig_root,'--output',$no_fig_out),0,'public builder publishes a valid figureless book');
ok(-s File::Spec->catfile($no_fig_out,'archive','Archive.pdf'),'figureless build produces its PDF');
my $empty_geometry=do { local $/; open my $fh,'<:raw',File::Spec->catfile($no_fig_out,'archive','figure-geometry.tsv') or die $!; <$fh> };
my $geometry_header=join("\t",qw(scope token actual_filename original_width original_totalheight render_width render_totalheight linewidth heightlimit scaled original_image_totalheight render_image_totalheight caption_totalheight original_depth render_depth))."\n";
is($empty_geometry,$geometry_header,'figureless geometry TSV contains the exact header and zero data rows');
is(sha256_hex(do { local $/; open my $fh,'<:raw',$text_only or die $!; <$fh> }),$source_before,'figureless public build leaves its selected source bytes unchanged');

done_testing();
