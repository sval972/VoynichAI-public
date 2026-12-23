from pathlib import Path
import sys,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
assert read('data/metadata/E946_preregistration.json')['before_implementation_or_search']
names=['E931_clock.py','authorize_E931_call.py','issue_E931_launch_permit.py','prepare_E931_reading.py','record_E931_reading.py','E931_worker.py','E931_io.py','E931_driver.py','E931_contract.py','E931_reference.py','final_E931.py']
for name in names:
 s=(R/'tools'/name).read_text(encoding='utf8').replace('E931','E946')
 if name=='E931_contract.py':
  a=s.index('PATTERN=');b=s.index('\n',a)
  s=s[:a]+'''PATTERN=re.compile(r'(?<![A-Za-z0-9_:/@?&#=.-])https://www\\.e-rara\\.ch/(?:[a-z0-9_-]{1,32}/)?content/titleinfo/[0-9]{1,12}/?(?=$|[\\s"\\x27()\\[\\]{}<>`,])')'''+s[b:]
 if name=='E931_reference.py':
  s=s.replace("'catalogue.bnf.fr'","'www.e-rara.ch'")
  a=s.index("  path=window[start:end];prefix=");b=s.index('\n  uri=window[first:end]',a)
  s=s[:a]+'''  path=window[start:end]
  if path.endswith('/'):path=path[:-1]
  parts=path.split('/')
  if len(parts)==4:
   collection=parts.pop(0)
   if not 1<=len(collection)<=32 or any(c not in set(string.ascii_lowercase+string.digits+'_-')for c in collection):continue
  if len(parts)!=3 or parts[:2]!=['content','titleinfo']:continue
  ident=parts[2]
  if not 1<=len(ident)<=12 or any(c not in string.digits for c in ident):continue'''+s[b:]
 ast.parse(s);(R/'tools'/name.replace('E931','E946')).open('xb').write(s.encode())
s=(R/'data/metadata/E931_capture_code.js.txt').read_text().replace('E931','E946')
a=s.index('const args=');b=s.index(';',a)
s=s[:a]+'const args='+json.dumps(read('data/metadata/E946_tool_plan.json')['calls'][0],separators=(',',':'))+s[b:]
(R/'data/metadata/E946_capture_code.js.txt').open('xb').write(s.encode())
write('data/metadata/E946_version_lineage.json',dict(utc=now(),old_versions_preserved=True,new_literal_predicate_only=True,old_code_bindings={f'tools/{n}':sha(f'tools/{n}')for n in names},capture_old_SHA256=sha('data/metadata/E931_capture_code.js.txt')))
print('E946 separate literal-scanner/window/driver/capture versions created; no search.')
