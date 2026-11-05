from __future__ import annotations
from pathlib import Path
import hashlib, json, subprocess
from PIL import Image, ImageChops
SOURCE=Path('/Users/oubiwann/lab/calyau/problemarium/.worktrees/release-1.1.x')
ART=Path('/Users/oubiwann/lab/calyau/problemarium/.worktrees/planning/project02-perl-rehabilitation/arc02-corrected-collection/slice01-editorial-corrections/artifacts')
BASE='b4cb930cf5adc44502db263fc4a874da07f08ec9'
OUT=ART/'pdf-renders'; before=OUT/'before'; after=OUT/'after'; diff=OUT/'diff'
for p in (before,after,diff): p.mkdir(parents=True,exist_ok=True)
cases=['Problems/10-Differential-Equations/002-diff-eq-2/diff2fig1.pdf','Problems/10-Differential-Equations/002-diff-eq-2/diff2fig2.pdf','Problems/10-Differential-Equations/003-diff-eq-3/diff3plots.pdf']
rows=[]
for rel in cases:
 stem=Path(rel).stem
 old=before/f'{stem}.pdf'; new=after/f'{stem}.pdf'
 old.write_bytes(subprocess.check_output(['git','-C',str(SOURCE),'show',f'{BASE}:{rel}']))
 new.write_bytes((SOURCE/rel).read_bytes())
 for inp,outdir in [(old,before),(new,after)]:
  prefix=outdir/stem
  subprocess.run(['/opt/homebrew/bin/pdftoppm','-singlefile','-png','-r','144','-cropbox',str(inp),str(prefix)],check=True,capture_output=True,text=True)
 oi=Image.open(before/f'{stem}.png').convert('RGB'); ni=Image.open(after/f'{stem}.png').convert('RGB')
 if oi.size!=ni.size: raise AssertionError(f'{rel}: render dimensions differ {oi.size}/{ni.size}')
 d=ImageChops.difference(oi,ni)
 bbox=d.getbbox()
 if bbox is None or bbox[3] > 40: raise AssertionError(f'{rel}: pixel changes exceed top title strip: {bbox}')
 d.save(diff/f'{stem}-diff.png')
 changed=sum(1 for v in d.get_flattened_data() if v!=(0,0,0))
 rows.append({'path':rel,'resolution_dpi':144,'cropbox':True,'image_size':oi.size,'difference_bbox':bbox,'different_pixels':changed,'within_top_title_strip':bbox[3]<=40,'before_sha256':hashlib.sha256((before/f'{stem}.png').read_bytes()).hexdigest(),'after_sha256':hashlib.sha256((after/f'{stem}.png').read_bytes()).hexdigest(),'before_png':str(before/f'{stem}.png'),'after_png':str(after/f'{stem}.png'),'diff_png':str(diff/f'{stem}-diff.png')})
print(json.dumps({'baseline':BASE,'render_command':'/opt/homebrew/bin/pdftoppm -singlefile -png -r 144 -cropbox','results':rows},indent=2))
(ART/'pdf-pixel-proof.json').write_text(json.dumps({'baseline':BASE,'render_command':'/opt/homebrew/bin/pdftoppm -singlefile -png -r 144 -cropbox','results':rows},indent=2)+'\n')
