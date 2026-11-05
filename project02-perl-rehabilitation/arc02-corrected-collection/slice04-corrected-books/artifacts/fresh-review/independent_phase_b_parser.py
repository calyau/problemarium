"""Fresh independently enumerated Git-pinned parser projection. No harness import/main/models."""
import datetime,hashlib,json,os,stat,subprocess,zipfile,time
from pathlib import Path
B=Path(__file__).resolve().parent;E=B/'phase-b';bound=json.loads((E/'immutable-source-binding.json').read_text());meta=json.loads((E/'private-export.json').read_text());source=Path(meta['source']);private=Path(meta['private']);out=private/'independent parse output';assert not out.exists() and source not in out.parents;out.mkdir();scratch=out/'inputs';scratch.mkdir();octave='/opt/homebrew/bin/octave-cli'
sha=lambda data:hashlib.sha256(data).hexdigest()
def snapshot():
 rows=[]
 for p in sorted(source.rglob('*'),key=lambda p:os.fsencode(str(p.relative_to(source)))):
  s=p.lstat();row={'path':str(p.relative_to(source)),'type':'symlink' if p.is_symlink() else 'dir' if p.is_dir() else 'file','mode':oct(stat.S_IMODE(s.st_mode)),'mtime_ns':s.st_mtime_ns}
  if p.is_file():data=p.read_bytes();row.update(bytes=len(data),sha256=sha(data))
  elif p.is_symlink():row['target']=os.readlink(p)
  rows.append(row)
 return rows
before=snapshot();(E/'source-before-parser.json').write_text(json.dumps(before,indent=2)+'\n');ordinary=[];alternate=[];members=[]
for row in bound:
 p=source/row['path'];suffix=p.suffix.lower()
 if suffix in {'.m','.mnot','.mfile','.asv'}:
  data=p.read_bytes();assert sha(data)==row['sha256'];r={'path':row['path'],'sha256':sha(data),'bytes':len(data),'class':'ordinary' if suffix=='.m' else 'alternate','mode':row['mode']};(ordinary if suffix=='.m' else alternate).append((r,data,p.name))
 elif suffix=='.zip':
  with zipfile.ZipFile(p) as z:
   for entry in z.infolist():
    if not entry.is_dir() and Path(entry.filename).suffix.lower()=='.m':
     data=z.read(entry);members.append(({'path':row['path']+'::'+entry.filename,'sha256':sha(data),'bytes':len(data),'class':'zip member','mode':None},data,Path(entry.filename).name))
inputs=[]
for n,(r,data,leaf) in enumerate(ordinary+alternate+members):
 d=scratch/str(n);d.mkdir();target=d/leaf;target.write_bytes(data);inputs.append(dict(r,scratch=str(target)))
(E/'parser-inputs.json').write_text(json.dumps(inputs,indent=2)+'\n');manifest=out/'inputs.json';manifest.write_text(json.dumps(inputs));resultpath=out/'results.json';q=lambda p:"'"+str(p).replace("'","''")+"'"
script=out/'parse_projection.m';script.write_text("inputs=jsondecode(fileread("+q(manifest)+"));\nrows=struct('path',{},'ok',{},'identifier',{},'message',{});\nfor k=1:numel(inputs)\n try\n  __parse_file__(inputs(k).scratch,false);\n  rows(k)=struct('path',inputs(k).path,'ok',true,'identifier','','message','');\n catch err\n  rows(k)=struct('path',inputs(k).path,'ok',false,'identifier',err.identifier,'message',err.message);\n end\nend\nfid=fopen("+q(resultpath)+",'w');fputs(fid,jsonencode(rows));fclose(fid);\nfprintf('ACTUAL_OCTAVE=%s\\n',version);\n")
argv=[octave,'--no-init-file','--no-site-file','--no-history','--quiet',str(script)];start=time.monotonic();run=subprocess.run(argv,cwd=out,capture_output=True,text=True,timeout=180);(E/'parser.stdout').write_text(run.stdout);(E/'parser.stderr').write_text(run.stderr);assert run.returncode==0,run.stderr;results=json.loads(resultpath.read_text());assert len(results)==len(inputs) and [r['path'] for r in results]==[r['path'] for r in inputs];(E/'parser-results.json').write_text(json.dumps(results,indent=2)+'\n');(E/'parse_projection.m').write_text(script.read_text())
failures=[r for r in results if not r['ok']];assert len(failures)==1 and failures[0]['path']=='Old and Unused Files/Working Files/hw2_prob1.asv',failures
assert all(r['ok'] for r in results[:len(ordinary)]);after=snapshot();assert before==after;(E/'source-after-parser.json').write_text(json.dumps(after,indent=2)+'\n')
report={'reviewer':'/root/project02_arc01_review','model':'OpenAI gpt-6.1-sol/high','pin':meta['pin'],'selection':'own complete1917Git-object export inventory; no doer helper import or numerical harness','ordinary_paths':len(ordinary),'ordinary_unique_contents':len({r['sha256'] for r,d,n in ordinary}),'alternate_paths':len(alternate),'zip_members':len(members),'parser_inputs':len(inputs),'ordinary_successes':sum(r['ok'] for r in results[:len(ordinary)]),'total_successes':sum(r['ok'] for r in results),'sole_expected_negative':failures,'source_snapshot_entries':len(before),'source_files':sum(r['type']=='file' for r in before),'source_directories':sum(r['type']=='dir' for r in before),'full_source_paths_types_modes_mtime_bytes_unchanged':True,'argv':argv,'cwd':str(out),'exit':run.returncode,'seconds':round(time.monotonic()-start,4),'stdout_sha256':sha(run.stdout.encode()),'stderr_sha256':sha(run.stderr.encode()),'numerical_models_executed':0,'module_main_called':False,'completed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()};assert (report['ordinary_paths'],report['ordinary_unique_contents'],report['alternate_paths'],report['zip_members'],report['parser_inputs'])==(140,54,13,1,154);(E/'independent-parser-summary.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
