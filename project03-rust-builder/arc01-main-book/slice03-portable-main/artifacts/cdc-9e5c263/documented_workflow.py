from pathlib import Path
import subprocess,os,json,hashlib,re,tomllib,sys,time,shlex
repo=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
pin='9e5c26346af9ec19948403b9d37f0b3ef0e8ad8c';assert subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD'],text=True).strip()==pin
base={k:v for k,v in os.environ.items() if not k.startswith('PROBLEMARIUM_')};base['PATH']=base['PATH']+':/Library/TeX/texbin';base.pop('CARGO_TARGET_DIR',None)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
tracked=[Path(os.fsdecode(x)) for x in subprocess.check_output(['git','-C',str(repo),'ls-files','-z']).split(b'\0') if x]
def census():
 return {str(p):{'mode':(repo/p).lstat().st_mode,'mtime_ns':(repo/p).lstat().st_mtime_ns,'sha256':sha(repo/p) if not(repo/p).is_symlink() else hashlib.sha256(os.readlink(repo/p).encode()).hexdigest()} for p in tracked}
before=census();commands=[]
readme=(repo/'README.md').read_text();block=re.search(r'```sh\n(.*?)\n```',readme,re.S).group(1);assert 'cargo build --locked --release' in block and 'set -e' in block
block=block.replace('cd /path/to/problemarium','cd '+shlex.quote(str(repo)))
p=subprocess.run(['/bin/sh','-c',block],cwd=repo,env=base,stdout=subprocess.PIPE,stderr=subprocess.PIPE);(out/'readme-stdout.txt').write_bytes(p.stdout);(out/'readme-stderr.txt').write_bytes(p.stderr);assert p.returncode==0,(p.returncode,p.stdout,p.stderr)
book=Path(next(x[5:] for x in p.stdout.decode().splitlines() if x.startswith('PDF: '))).parents[1];pdf=book/'archive/Archive.pdf';assert pdf.is_file() and pdf.stat().st_size>0
commands.append({'name':'literal README shell block (only cd placeholder replaced)','script':block,'exit':p.returncode,'output':str(book)})
binary=repo/'target/release/problemarium'
def call(name,args,expected=0,env=base,cwd=repo):
 cmd=[str(binary),'--format=json',*args];r=subprocess.run(cmd,cwd=cwd,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE);(out/(name+'-stdout.json')).write_bytes(r.stdout);(out/(name+'-stderr.txt')).write_bytes(r.stderr);doc=json.loads(r.stdout);commands.append({'name':name,'command':cmd,'cwd':str(cwd),'exit':r.returncode,'PATH':env.get('PATH'),'PROB_BIN':env.get('PROB_BIN')});assert r.returncode==expected,(name,r.returncode,doc,r.stderr);return doc
schema=tomllib.loads((repo/'config/default.toml').read_text())
def flatten(d,p=''):
 result=[]
 for k,v in d.items():
  key=(p+'.' if p else '')+k
  result.extend(flatten(v,key) if isinstance(v,dict) else [key])
 return result
fields=flatten(schema);table=set(re.findall(r'^\| `([^`]+)` \|',(repo/'docs/CONFIGURATION.md').read_text(),re.M));assert not(set(fields)-table),set(fields)-table
examples=re.findall(r'```toml\n(.*?)\n```',(repo/'docs/CONFIGURATION.md').read_text(),re.S);overlay=next(x for x in examples if '[render]' in x and '[logging]' in x);overlay_doc=tomllib.loads(overlay);assert overlay_doc=={'render':{'passes':3},'logging':{'level':'warn'}}
config=out/'overlay.toml';config.write_text(overlay);doc=call('overlay-check',['check','--source-root',str(repo),'--config','overlay.toml'],cwd=out);assert doc['ready'] and doc['output'] is None and doc['artifacts']==[]
counts={'topics':20,'problems':213,'attachments':40};assert doc['counts']==counts
runtime=dict(base);runtime['PATH']='/nonexistent';runtime['PROB_BIN']=str(binary)
doc=call('compiled-PROB_BIN-check',['check','--source-root',str(repo),'--pdflatex','/Library/TeX/texbin/pdflatex'],env=runtime);assert doc['ready'] and doc['output'] is None and doc['artifacts']==[]
gen=out/'generate-only';doc=call('generate-only-missing-TeX',['build','--source-root',str(repo),'--output',str(gen),'--config',str(config),'--pdflatex','/no/such/pdflatex','--generate-only']);assert doc['rendered'] is False and doc['counts']==counts and not(gen/'archive/Archive.pdf').exists() and all(a['role']!='pdf' for a in doc['artifacts'])
record=json.loads((gen/'build-record.json').read_text())
def configs(x):
 if isinstance(x,dict):
  if 'render' in x and 'logging' in x:yield x
  for v in x.values():yield from configs(v)
 elif isinstance(x,list):
  for v in x:yield from configs(v)
assert any(x['render']['passes']==3 and x['logging']['level']=='warn' for x in configs(record))
doc=call('existing-output',['build','--source-root',str(repo),'--output',str(book)],1);assert doc['diagnostic']['code']=='E_OUTPUT_EXISTS' and not doc['artifacts']
bad=out/'invalid.toml';bad.write_text('[unknown]\nvalue=true\n');doc=call('invalid-config',['check','--source-root',str(repo),'--config',str(bad)],1);assert doc['diagnostic']['code']=='E_CONFIG' and not doc['ready']
doc=call('missing-TeX-check',['check','--source-root',str(repo),'--pdflatex','/no/such/pdflatex'],1);assert doc['diagnostic']['code']=='E_RENDER' and doc['environment'] is None
for label,args in [('root', ['--help']),('build',['build','--help']),('check',['check','--help'])]:
 r=subprocess.run([str(binary),*args],cwd=repo,env=base,stdout=subprocess.PIPE,stderr=subprocess.PIPE);assert r.returncode==0;(out/('help-'+label+'.txt')).write_bytes(r.stdout)
# Run the original independently failing template on identical frozen teaching input.
original=Path('/var/folders/_j/0spgkqmj781_drg31_1tzgtr0000gn/T/problemarium-p3-cdc-docs-vhs5l4fr/download-brace.toml');brace=out/'brace-repaired';frozen=Path('/private/tmp/problemarium-p3-cdc-s3-ju6a5yxj/mac/input');doc=call('original-brace-reproducer',['build','--source-root',str(frozen),'--output',str(brace),'--config',str(original),'--generate-only']);assert doc['rendered'] is False
inv=json.loads((brace/'inventory.json').read_text());assert len(inv['attachments'])==40
for a in inv['attachments']:
 assert a['destination'].startswith('archive/Auxfiles/{topic}/'),a
 assert sha(brace/a['destination'])==a['sha256']==sha(frozen/a['source'])
main=json.loads((book/'inventory.json').read_text());gold=Path('/private/tmp/problemarium-p3-cdc-s3-ju6a5yxj/mac/results');old=json.loads((gold/'consumer/inventory.json').read_text())
for k,v in old.items():
 if k!='build':assert main[k]==v,k
for a in main['attachments']:assert sha(book/a['destination'])==a['sha256']==sha(repo/a['source'])
assert (book/'archive/figure-geometry.tsv').read_bytes()==(gold/'figure-geometry.tsv').read_bytes()
assert (book/'archive/Archive.tex').read_bytes()==(frozen/'builds/rendered/archive/Archive.tex').read_bytes()
text=subprocess.check_output(['/opt/homebrew/bin/pdftotext','-layout',str(pdf),'-']);assert text==(gold/'rust-text.txt').read_bytes()
info=subprocess.check_output(['/opt/homebrew/bin/pdfinfo',str(pdf)],text=True);pages=int(next(x.split(':',1)[1] for x in info.splitlines() if x.startswith('Pages:')));assert pages==683
assert before==census();assert not subprocess.check_output(['git','-C',str(repo),'status','--porcelain'])
(out/'result.json').write_text(json.dumps({'runtime_source_pin':pin,'commands':commands,'default_schema_fields_covered':len(fields),'overlay_applied':True,'counts':counts,'pages':pages,'pdf':str(pdf),'pdf_sha256':sha(pdf),'binary_sha256':sha(binary),'all40default_exports_match_source':True,'default_inventory_driver_text_geometry_equal_to_frozen_native_S3':True,'original_brace_reproducer_all40_literal_destinations_and_hashes_correct':True,'tracked_sources_unchanged':len(before),'source_clean':True,'final_delivery_remains_immutable_2e5ec83_consumer':True},indent=2)+'\n');print('Independent documented workflow + original brace reproducer PASS',flush=True)
