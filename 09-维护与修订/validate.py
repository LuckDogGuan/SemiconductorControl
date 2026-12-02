from pathlib import Path
import re
from urllib.parse import unquote
R=Path(__file__).resolve().parent.parent
errors=[]
md=[p for p in R.rglob('*.md') if not any(x in p.relative_to(R).parts for x in ('.venv','.local','.git','build'))]
for f in md:
 for dest in re.findall(r'\]\(([^)]+)\)',f.read_text(encoding='utf-8-sig')):
  if dest.startswith(('https://','http://','#')):continue
  if not (f.parent/unquote(dest.split('#',1)[0])).exists(): errors.append((str(f.relative_to(R)),dest))
weeks=list((R/'02-每周计划').rglob('W*.md'))
if len(weeks)!=12:errors.append(('weeks',len(weeks)))
for i in range(1,13):
 w=f'W{i:02}'
 for f in [R/'04-笔记'/w/'note.md',R/'04-笔记'/w/'report.md',R/'code'/w.lower()/'README.md']:
  if not f.is_file():errors.append(('missing',str(f)))
print(f'markdown={len(md)}; weeks={len(weeks)}; broken_local_links={len(errors)}')
for e in errors:print(e)
raise SystemExit(bool(errors))
