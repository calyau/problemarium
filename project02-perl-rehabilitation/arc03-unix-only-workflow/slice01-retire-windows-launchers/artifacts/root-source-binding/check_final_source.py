from pathlib import Path
import argparse,hashlib,json,subprocess
p=argparse.ArgumentParser();p.add_argument('--pin',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
repo='/Users/oubiwann/lab/calyau/problemarium/.worktrees/release-1.1.x';base='692659383ed977a87129d379873342c839b4c1fe'
def git(*args): return subprocess.check_output(['git','-C',repo,*args])
def blob(pin,path): return git('show',pin+':'+path)
def sha(b):return hashlib.sha256(b).hexdigest()
assert git('rev-parse','HEAD').decode().strip()==a.pin
assert not git('status','--porcelain'), 'worktree not clean'
subprocess.run(['git','-C',repo,'merge-base','--is-ancestor',base,a.pin],check=True)
actual={x.split('\t')[1]:x.split('\t')[0] for x in git('diff','--name-status',base,a.pin).decode().splitlines()}
expected={'Archive.bat':'D','Autorunperl.bat':'D','README.md':'M','docs/BUILDING.md':'M','docs/provenance/CONTRIBUTORS.md':'M'}
assert actual==expected,actual
assert git('symbolic-ref','--short','HEAD').decode().strip()=='release/1.1.x'
for path,status in expected.items():
 if status=='M':
  assert git('ls-tree',base,'--',path).split(b' ',1)[0]==git('ls-tree',a.pin,'--',path).split(b' ',1)[0],path
qa=Path('/private/tmp/problemarium-book-qa/frozen-54596d1');proof=json.loads((qa/'input-and-relocation-proof.json').read_text())
files={rel:row['sha256'] for rel,row in proof['payload'].items()}
for rel in ['archive/Archive.tex','archivenew/ArchiveNew.tex','archive/inventory.json','archivenew/inventory.json']:files[rel]=sha(blob(base,rel))
for rel,h in files.items():assert sha(blob(a.pin,rel))==h,rel
protected={ref:git('rev-parse',ref).decode().strip() for ref in ['main','release/1.0.x','1.0.0^{}']}
assert set(protected.values())=={'24d5096e31ab63f68f4b5f9d7fd19aee98c3f4a0'},protected
assert git('rev-parse','1.0.0').decode().strip()=='5fd3b0b2cfb4c0b86d70edfa8a284c0acce23b01'
assert git('remote','get-url','origin').decode().strip()=='git@github.com:calyau/problemarium.git'
metadata=git('show','-s','--format=%H%n%an <%ae>%n%cn <%ce>%n%B',a.pin).decode()
r={'status':'PASS','pin':a.pin,'base':base,'exact_arc3_changes':actual,'unchanged_saved_products_and_downloads':files,'protected_refs':protected,'clean':True,'commit_metadata':metadata}
a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({'status':'PASS','pin':a.pin,'verified_products':len(files),'evidence':str(a.output)},indent=2))
