from pathlib import Path
import re,html,urllib.parse,json,sys,collections
root=Path(sys.argv[1]).resolve()
files=[root/'README.md',*sorted((root/'docs').rglob('*.md')),root/'old/README.md']
def prose(path):
 out=[];fence=None
 for line in path.read_text().splitlines():
  m=re.match(r'^\s*(`{3,}|~{3,})',line)
  if m:
   if fence is None:fence=m.group(1)[0]
   elif m.group(1)[0]==fence:fence=None
   continue
  if fence is None:out.append(line)
 return '\n'.join(out)
def anchors(path):
 text=prose(path);counts=collections.Counter();result=set(re.findall(r'(?:id|name)=[\"\x27]([^\"\x27]+)',text))
 for m in re.finditer(r'^ {0,3}#{1,6}\s+(.+?)(?:\s+#+\s*)?$',text,re.M):
  heading=html.unescape(re.sub(r'<[^>]*>','',m.group(1)))
  heading=re.sub(r'\[([^]]+)\]\([^)]*\)',r'\1',heading)
  key=re.sub(r'[^\w -]','',heading.lower()).replace(' ','-');n=counts[key];counts[key]+=1
  result.add(key+(f'-{n}' if n else ''))
 return result
checks=[];bad=[]
for f in files:
 text=prose(f);refs={k.casefold():(a or b) for k,a,b in re.findall(r'^ {0,3}\[([^]]+)\]:\s*(?:<([^>]+)>|(\S+))',text,re.M)}
 targets=[(m.group(1) or m.group(2),'inline') for m in re.finditer(r'\]\(\s*(?:<([^>]+)>|([^\s)]+))(?:\s+[^)]*)?\)',text)]
 for m in re.finditer(r'\[([^]\n]*)\]\[([^]\n]*)\]',text):
  label=(m.group(2) or m.group(1)).casefold()
  if label in refs:targets.append((refs[label],'reference'))
  else:bad.append({'file':str(f.relative_to(root)),'missing_reference':label})
 # Resolve only used shortcut references; unused [//] comment definitions are not links.
 body=re.sub(r'^ {0,3}\[[^]]+\]:.*$', '', text, flags=re.M)
 targets += [(dest,'shortcut-reference') for label,dest in refs.items() if re.search(r'\['+re.escape(label)+r'\]',body,re.I)]
 for dest,kind in targets:
  url=urllib.parse.urlsplit(dest)
  if url.scheme or url.netloc:continue
  target=(f.parent/urllib.parse.unquote(url.path)).resolve() if url.path else f
  item={'file':str(f.relative_to(root)),'destination':dest,'kind':kind,'exists':target.exists()}
  if url.fragment:
   markdown=target/'README.md' if target.is_dir() else target
   item['anchor_exists']=markdown.is_file() and markdown.suffix.lower()=='.md' and urllib.parse.unquote(url.fragment) in anchors(markdown)
  checks.append(item)
  if not item['exists'] or item.get('anchor_exists') is False:bad.append(item)
print(json.dumps({'files':len(files),'local_targets':len(checks),'anchor_targets':sum('anchor_exists' in c for c in checks),'checks':checks,'failures':bad},indent=2))
sys.exit(bool(bad))
