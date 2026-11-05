"""Own final public real-TeX proof of a P/S collision unique within each phase."""
import json,subprocess,hashlib
from pathlib import Path
B=Path(__file__).resolve().parent;run=json.loads((B/'actual-final-linux/run-summary.json').read_text());base=run['container_prefix'];src=run['container_source'];private=Path(run['private'])
code=r'''
import pathlib,shutil,subprocess,json,hashlib,sys
base=pathlib.Path(sys.argv[1]);src=pathlib.Path(sys.argv[2]);root=base/'cross phase source with spaces';out=base/'cross phase actual output';root.mkdir();(root/'archive').mkdir()
for f in ['ArchiveHeader.tex','nosolution.tex']:shutil.copyfile(src/'archive'/f,root/'archive'/f)
p1=root/'Problems/01-Scope/001-First';p2=root/'Problems/01-Scope/002-Second';p1.mkdir(parents=True);p2.mkdir(parents=True)
first=p1/'First.tex';first.write_text('% Example\nStable successor: \\probref{id:Problems/01-Scope/002-Second/P}.\n');(p1/'First-Solution.tex').write_text('% Example solution\nWritten solution body.\n');(p2/'Second.tex').write_text('% Example Solution\nSecond problem body.\n')
argv=['/usr/local/bin/perl',str(src/'Archive.pl'),'--source-root',str(root),'--output',str(out)]
r=subprocess.run(argv,capture_output=True,text=True);assert r.returncode==0,r.stderr
inv=json.loads((out/'inventory.json').read_text());assert inv['inputs'][0]['references']['solution_aliases']==[];assert inv['inputs'][1]['references']['problem_aliases']==[]
aux=(out/'archive/Archive.aux').read_text();assert '\\newlabel{prob:Example Solution}' not in aux;assert '\\newlabel{prob:Example}' in aux;assert '\\newlabel{prob:Example Solution Solution}' in aux
for scope in ['001-First/P','001-First/S','002-Second/P','002-Second/S']:assert '\\newlabel{prob:id:Problems/01-Scope/'+scope+'}' in aux
before=first.read_bytes();first.write_bytes(before+b'\\probref{Example Solution}\n');negative=base/'cross phase rejected output';r2=subprocess.run(argv[:-1]+[str(negative),'--generate-only'],capture_output=True,text=True);assert r2.returncode==1 and not negative.exists();assert 'ambiguous legacy' in r2.stderr
first.write_bytes(before)
print(json.dumps({'pin':sys.argv[3],'positive_command':argv,'positive_exit':r.returncode,'negative_exit':r2.returncode,'negative_stderr':r2.stderr,'actual_combined_pool_ambiguity':'Example Solution','unique_within_each_separate_phase':True,'correctly_suppressed_actual_global_label':True,'all_four_actual_stable_labels':True,'positive_output':str(out)}))
'''
argv=['docker','exec','--user','65534:65534','--env','texmf_casefold_search=0','--env','TMPDIR='+base+'/scratch',run['container'],'python3','-c',code,base,src,run['pin']];r=subprocess.run(argv,capture_output=True,text=True);(B/'actual-final-linux/crossphase.stdout').write_text(r.stdout);(B/'actual-final-linux/crossphase.stderr').write_text(r.stderr);assert r.returncode==0,r.stderr
x=json.loads(r.stdout);subprocess.run(['docker','cp',run['container']+':'+x['positive_output'],str(private/'crossphase')],check=True);x['host_output']=str(private/'crossphase');(B/'actual-final-linux/independent-crossphase-proof.json').write_text(json.dumps(x,indent=2)+'\n');print(json.dumps(x,indent=2))
