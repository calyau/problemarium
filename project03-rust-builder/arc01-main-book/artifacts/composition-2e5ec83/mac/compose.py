from pathlib import Path
import subprocess,sys,os,json,hashlib,time
source=Path(sys.argv[1]);binary=Path(sys.argv[2]);tex=sys.argv[3];golden=Path(sys.argv[4]);out=Path(sys.argv[5]);out.mkdir(parents=True,exist_ok=True)
env={k:v for k,v in os.environ.items() if not k.startswith('PROBLEMARIUM_')};env['PATH']='/nonexistent';original=json.loads((golden/'source-before.json').read_text())
def census():
 result={}
 for rel in original:
  p=source/rel;m=p.stat();result[rel]={'kind':'dir' if p.is_dir() else 'file','mode':m.st_mode,'mtime_ns':m.st_mtime_ns,'sha256':hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else None}
 return result
before=census();commands=[]
def call(name,args):
 cmd=[str(binary),'--format=json',*args];r=subprocess.run(cmd,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE);(out/(name+'-stdout.json')).write_bytes(r.stdout);(out/(name+'-stderr.txt')).write_bytes(r.stderr);assert r.returncode==0,(name,r.stderr,r.stdout);j=json.loads(r.stdout);commands.append({'name':name,'command':cmd,'exit':r.returncode,'PATH':'/nonexistent'});return j
check=call('check',['check','--source-root',str(source),'--pdflatex',tex]);assert check['ready'] and check['collection']=='main' and check['counts']=={'topics':20,'problems':213,'attachments':40};assert check['output'] is None and not check['artifacts']
gen=source/'builds/arc-composition-generate';j=call('generate',['build','--source-root',str(source),'--output',str(gen),'--generate-only','--pdflatex','/missing/renderer']);assert not j['rendered'] and not(gen/'archive/Archive.pdf').exists()
book=source/'builds/arc-composition-full';j=call('render',['build','--source-root',str(source),'--output',str(book),'--pdflatex',tex]);assert j['rendered'] and j['counts']==check['counts'];old=json.loads((golden/'consumer/inventory.json').read_text());new=json.loads((book/'inventory.json').read_text())
for key,value in old.items():
 if key!='build':assert new[key]==value,key
assert (book/'archive/figure-geometry.tsv').read_bytes()==(golden/'figure-geometry.tsv').read_bytes()
text=subprocess.check_output(['/usr/bin/pdftotext' if sys.platform.startswith('linux') else '/opt/homebrew/bin/pdftotext','-layout',str(book/'archive/Archive.pdf'),'-']);assert text==(golden/'rust-text.txt').read_bytes()
for a in new['attachments']:assert hashlib.sha256((book/a['destination']).read_bytes()).hexdigest()==a['sha256']
after=census();assert before==after
(out/'result.json').write_text(json.dumps({'source_pin':'2e5ec8302601301f284b063b1b8bdd6da52399bb','reference_pin':'fc63ef9fc03a65a6cf740666341f5c5db5be926f','uid':os.getuid(),'commands':commands,'counts':check['counts'],'source_entries_unchanged':len(before),'semantic_inventory_equal_to_native_S3':True,'full_text_geometry_equal_to_native_S3':True,'all40export_hashes_equal':True,'real_rendered_pdf_sha256':hashlib.sha256((book/'archive/Archive.pdf').read_bytes()).hexdigest(),'final_delivery_remains_frozen_UI_tested_S3_consumer':True},indent=2)+'\n');print('ARC COMPOSITION ACTUAL INTEGRATED WORKFLOW PASS',sys.platform,flush=True)
