from pathlib import Path
import re,json
base=Path(__file__).resolve().parent
rows=json.loads((base/'linux/composition-checks.json').read_text())
for row,book in [(rows[0],'archive'),(rows[1],'archivenew')]:
 log=(base/row['label']/book/'pdflatex-pass-3.log').read_text(errors='replace')
 matches=re.findall(r"LaTeX Warning: Label `([^']+)'\s+multiply\s+defined\.",log,re.S)
 row['duplicate_labels']=matches; row['duplicate_label_count']=len(matches)
 (base/'linux'/(row['label']+'-reference-warnings.txt')).write_text('\n'.join(matches)+'\n')
(base/'linux/composition-checks.json').write_text(json.dumps(rows,indent=2)+'\n')
assert rows[0]['duplicate_label_count']==18
assert rows[1]['duplicate_label_count']==0
print('Complete multiline duplicate diagnostics: main18, staged0')
