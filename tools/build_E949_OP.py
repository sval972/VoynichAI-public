from pathlib import Path
import sys,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
assert read('data/metadata/E949_preregistration.json')['before_implementation_or_search']
names=['E946_clock.py','authorize_E946_call.py','issue_E946_launch_permit.py','prepare_E946_reading.py','record_E946_reading.py','E946_worker.py','E946_io.py','E946_driver.py','E946_contract.py','E946_reference.py','final_E946.py']
for name in names:
 s=(R/'tools'/name).read_text().replace('E946','E949')
 if name=='E946_contract.py':
  a=s.index('PATTERN=');b=s.index('\n',a)
  s=s[:a]+'''PATTERN=re.compile(r'(?<![A-Za-z0-9_:/@?&#=.-])https://zenodo\\.org/records?/[0-9]{1,20}/?(?=$|[\\s"\\x27()\\[\\]{}<>`,])')'''+s[b:]
 if name=='E946_reference.py':
  s=s.replace("'www.e-rara.ch'","'zenodo.org'")
  a=s.index('  path=window[start:end]');b=s.index('\n  uri=window[first:end]',a)
  s=s[:a]+'''  path=window[start:end]
  if path.endswith('/'):path=path[:-1]
  parts=path.split('/')
  if len(parts)!=2 or parts[0]not in ['record','records']:continue
  ident=parts[1]
  if not 1<=len(ident)<=20 or any(c not in string.digits for c in ident):continue'''+s[b:]
 ast.parse(s);(R/'tools'/name.replace('E946','E949')).open('xb').write(s.encode())
s=(R/'data/metadata/E946_capture_code.js.txt').read_text().replace('E946','E949');a=s.index('const args=');b=s.index(';',a)
s=s[:a]+'const args='+json.dumps(read('data/metadata/E949_tool_plan.json')['calls'][0],separators=(',',':'))+s[b:]
(R/'data/metadata/E949_capture_code.js.txt').open('xb').write(s.encode())
write('data/metadata/E949_version_lineage.json',dict(utc=now(),old_versions_preserved=True,new_exact_Zenodo_record_literal_predicate=True,old_code_bindings={f'tools/{n}':sha(f'tools/{n}')for n in names},capture_old_SHA256=sha('data/metadata/E946_capture_code.js.txt')))
print('E949 separate record-literal scanners/window/driver/capture created; no query.')
