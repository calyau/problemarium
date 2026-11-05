"""Source-only readiness derivation from an immutable accepted tree; no builder/TeX execution."""
from pathlib import Path
from collections import Counter,defaultdict
import json,re,hashlib,subprocess
base=Path(__file__).resolve().parent
source=Path(json.loads((base/'readiness-inputs.json').read_text())['immutable_local_git_copy'])
pin='6ea89292546a5dc8bf4137fcce57c6aba9a8ec47'
assert subprocess.check_output(['git','-C',str(source),'rev-parse','HEAD']).decode().strip()==pin
blobs={}
for item in subprocess.check_output(['git','-C',str(source),'ls-tree','-r','-z',pin]).split(b'\0'):
 if item:
  head,path=item.split(b'\t',1);mode,kind,oid=head.split();blobs[path.decode('utf-8','surrogateescape')]=(mode.decode(),oid.decode())
def read(path):
 data=(source/path).read_bytes();actual=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest();assert actual==blobs[path][1],path
 return data

def lexical(text):
 # Preserve line positions for source locators, ignore genuine unescaped comments.
 text=text.replace('\r\n','\n').replace('\r','\n');out=[];slashes=0;comment=False
 for char in text:
  if char=='\n':out.append(char);slashes=0;comment=False;continue
  if comment:out.append(' ');continue
  if char=='%' and slashes%2==0:comment=True;out.append(' ');continue
  out.append(char);slashes=slashes+1 if char=='\\' else 0
 return ''.join(out)
def escaped(text,index):
 n=0;index-=1
 while index>=0 and text[index]=='\\':n+=1;index-=1
 return n%2==1

def argument(text,start):
 while start<len(text) and text[start].isspace():start+=1
 if start==len(text) or text[start]!='{':return None,start
 level=1;i=start+1
 while i<len(text):
  if not escaped(text,i):
   if text[i]=='{':level+=1
   elif text[i]=='}':
    level-=1
    if level==0:return text[start+1:i],i+1
  i+=1
 raise AssertionError(('unterminated literal argument',text[start:start+100]))
def commands(text):
 wanted={'fig':3,'probref':1,'label':1,'ref':1,'eqref':1,'pageref':1,'figref':1,'href':2}
 body=lexical(text)
 for match in re.finditer(r'\\([A-Za-z@]+)(\*?)',body):
  name=match[1]
  if name not in wanted or escaped(body,match.start()):continue
  args=[];end=match.end()
  for _ in range(wanted[name]):
   value,end=argument(body,end)
   if value is None:break
   args.append(value)
  if len(args)==wanted[name]:yield {'macro':name,'star':bool(match[2]),'arguments':args,'line':body.count('\n',0,match.start())+1}

def mouth_key(value):
 # Ordinary current literal whitespace tokenization; deliberately NO strip().
 return re.sub(r'[ \t\r\n]+',' ',value)
def selected(folder,wanted,optional=False):
 matches=[p for p in folder.iterdir() if p.is_file() and p.name.lower()==wanted.lower()]
 assert len(matches)<=1,(folder,wanted,matches)
 if not matches:
  assert optional,(folder,wanted)
  return None
 return matches[0]
records=[];selected_tex=[];calls=[];figures=[];attachments=[];assets=set();states=defaultdict(Counter);topics=defaultdict(set)
for book,collection in [('main','Problems'),('staged','ProblemsNew')]:
 coll=source/collection
 for topic in sorted(p for p in coll.iterdir() if p.is_dir() and not p.name.startswith(('.','x'))):
  topics[book].add(topic.name)
  for problem in sorted(p for p in topic.iterdir() if p.is_dir() and not p.name.startswith(('.','x'))):
   stem=re.sub(r'^\d{3}-','',problem.name)
   primary=selected(problem,stem+'.tex');solution=selected(problem,stem+'-solution.tex',True)
   text=read(primary.relative_to(source).as_posix()).decode('cp1252');title=re.split(r'\r\n|\r|\n',text,maxsplit=1)[0].replace('%','').strip()
   state='absent' if solution is None else ('nonempty' if lexical(read(solution.relative_to(source).as_posix()).decode('cp1252')).strip() else 'placeholder')
   states[book][state]+=1
   scripts=[p for p in sorted(problem.iterdir()) if p.is_file() and p.suffix.lower() in ('.m','.mov') and not p.name.lower().startswith('x')]
   record={'book':book,'collection':collection,'topic':topic.name,'problem':problem.name,'title':title,'primary':primary.relative_to(source).as_posix(),'solution':solution.relative_to(source).as_posix() if solution else None,'solution_state':state,'stable_scopes':{phase:f'{collection}/{topic.name}/{problem.name}/{phase}' for phase in ['P','S']},'scripts':[]}
   for script in scripts:
    path=script.relative_to(source).as_posix();role='solution' if script.name.lower().endswith('sol.m') else 'problem';data=read(path)
    dest=f'{"archive" if book=="main" else "archivenew"}/Auxfiles/{topic.name}/{problem.name}/{script.name}'
    a={'book':book,'source':path,'destination':dest,'leaf':script.name,'role':role,'source_sha256':hashlib.sha256(data).hexdigest(),'problem_scope':f'{collection}/{topic.name}/{problem.name}','phase':'P' if role=='problem' else 'S','reference_scope':f'{collection}/{topic.name}/{problem.name}/{"P" if role=="problem" else "S"}','expected_bundle_destination':dest,'expected_pdf_relative_uri_decoded':'/'.join(Path(dest).parts[1:]),'source_pin':pin};attachments.append(a);record['scripts'].append(a)
   records.append(record)
   for phase,file in [('P',primary),('S',solution)]:
    if file is None:continue
    path=file.relative_to(source).as_posix();data=read(path);body=data.decode('cp1252')
    url_spans={
      'Problems/10-Differential-Equations/001-diff-eq-1/diff-eq-1-solution.tex':(b'../activlab/activlab.html',b'http://web.mit.edu/2.003/www/activlab/activlab.html'),
      'Problems/10-Differential-Equations/002-diff-eq-2/diff-eq-2-solution.tex':(b'../ActivLab/activlab.html',b'http://web.mit.edu/2.003/www/ActivLab/activlab.html')}
    expected=data;change=None
    if path in url_spans:
      old,new=url_spans[path];assert data.count(old)==1;expected=data.replace(old,new);change={'old_url_bytes':old.decode(),'new_url_bytes':new.decode(),'count':1}
    selected_tex.append({'path':path,'sha256':hashlib.sha256(data).hexdigest(),'scope':record['stable_scopes'][phase],'git_mode':blobs[path][0],'allowed_change':change,'expected_final_sha256':hashlib.sha256(expected).hexdigest()})
    for call in commands(body):
     call={**call,'path':path,'book':book,'scope':record['stable_scopes'][phase]}
     if call['macro']=='fig':
      token,options,caption=call['arguments'];asset=selected(problem,token+'.pdf');asset_path=asset.relative_to(source).as_posix();asset_data=read(asset_path);assets.add(asset_path)
      figures.append({**call,'token':token,'options':options,'caption':caption,'caption_length':len(caption),'actual_asset':asset_path,'asset_sha256':hashlib.sha256(asset_data).hexdigest()})
     else:calls.append(call)
# SINGLE combined P/S pool in each separate book, including absent/placeholder solution headings.
pools=defaultdict(lambda:defaultdict(list))
for r in records:
 for phase in ['P','S']:pools[r['book']][r['title']+(' Solution' if phase=='S' else '')].append(r['stable_scopes'][phase])
ambiguous={book:{key:scopes for key,scopes in pool.items() if len(scopes)>1} for book,pool in pools.items()}
requests=[]
for call in calls:
 if call['macro']!='probref':continue
 raw=call['arguments'][0];key=mouth_key(raw)
 target=[key[3:]] if key.startswith('id:') and any(key[3:] in r['stable_scopes'].values() for r in records if r['book']==call['book']) else pools[call['book']].get(key,[])
 requests.append({**call,'raw_key':raw,'mouth_key':key,'resolved_scopes':target})
ordinary_labels=defaultdict(list)
for call in calls:
 if call['macro']=='label':ordinary_labels[(call['scope'],mouth_key(call['arguments'][0]))].append(call)
ordinary_refs=[]
for call in calls:
 if call['macro'] in ['ref','eqref','pageref']:
  key=mouth_key(call['arguments'][0]);targets=ordinary_labels.get((call['scope'],key),[]);ordinary_refs.append({**call,'raw_key':call['arguments'][0],'mouth_key':key,'local_target_count':len(targets)})
summary={'source_pin':pin,'phase':'source-derived readiness only, no generator/TeX/PDF acceptance','book_problems':dict(Counter(r['book'] for r in records)),'topic_counts':{k:len(v) for k,v in topics.items()},'solution_states':{k:dict(v) for k,v in states.items()},'selected_tex_files':len(selected_tex),'selected_figure_calls':len(figures),'selected_unique_asset_files':len(assets),'macro_counts':dict(Counter(r['macro'] for r in calls)),'attachment_counts':dict(Counter(a['book'] for a in attachments)),'attachment_roles':dict(Counter(a['role'] for a in attachments)),'stable_heading_count':sum(len(r['stable_scopes']) for r in records),'combined_p_s_ambiguous_aliases':ambiguous,'probref_requests':len(requests),'probref_issues':[r for r in requests if len(r['resolved_scopes'])!=1],'ordinary_local_ref_issues':[r for r in ordinary_refs if r['local_target_count']!=1],'longest_caption':max(figures,key=lambda f:f['caption_length']),'nonempty_state_not_mathematical_verification':True}
for name,data in [('source-records',records),('selected-tex-identities',selected_tex),('figure-call-expectations',figures),('reference-call-expectations',calls),('problem-reference-resolution',requests),('ordinary-reference-resolution',ordinary_refs),('attachment-expectations',attachments),('derived-summary',summary)]:
 (base/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
print(json.dumps({k:v for k,v in summary.items() if k not in ['longest_caption','probref_issues','ordinary_local_ref_issues']},indent=2));print('Probref issues',len(summary['probref_issues']),'ordinary local issues',len(summary['ordinary_local_ref_issues']));print('Longest caption',summary['longest_caption']['caption_length'],summary['longest_caption']['path'])
