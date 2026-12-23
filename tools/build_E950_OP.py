from pathlib import Path
import sys,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
assert read('data/metadata/E950_preregistration.json')['before_implementation_or_search']
names=['E946_clock.py','authorize_E946_call.py','issue_E946_launch_permit.py','prepare_E946_reading.py','record_E946_reading.py','E946_worker.py','E946_io.py','E946_driver.py','E946_contract.py','E946_reference.py','final_E946.py']
for name in names:
 s=(R/'tools'/name).read_text().replace('E946','E950')
 if name=='E946_contract.py':
  a=s.index('PATTERN=');b=s.index('\n',a)
  s=s[:a]+'''PATTERN=re.compile(r'(?<![A-Za-z0-9_:/@?&#=.-])https?://(?:users|www)\\.iit\\.demokritos\\.gr/(?:[A-Za-z0-9]|[A-Za-z0-9~][A-Za-z0-9._~/-]{0,198}[A-Za-z0-9/])(?=$|[\\s"\\x27()\\[\\]{}<>`,])')'''+s[b:]
 if name=='E946_reference.py':
  s=s.replace("paths=alpha|set('._~/-:')","paths=alpha|set('._~/-')")
  s=s.replace("[window.find('https://',cursor)]","[window.find('http://',cursor),window.find('https://',cursor)]")
  s=s.replace("window[hoststart:hostend]!='www.e-rara.ch'","window[hoststart:hostend]not in ['users.iit.demokritos.gr','www.iit.demokritos.gr']")
  s=s.replace("window[start]not in alpha:","window[start]not in alpha|set('~'):")
  s=s.replace('end-start>240','end-start>200')
  a=s.index('  path=window[start:end]');b=s.index('\n  uri=window[first:end]',a)
  s=s[:a]+'''  path=window[start:end]
  if not 1<=len(path)<=200 or path[0]not in alpha|set('~')or path[-1]not in alpha|set('/'):continue'''+s[b:]
 ast.parse(s);(R/'tools'/name.replace('E946','E950')).open('xb').write(s.encode())
s=(R/'data/metadata/E946_capture_code.js.txt').read_text().replace('E946','E950');a=s.index('const args=');b=s.index(';',a)
s=s[:a]+'const args='+json.dumps(read('data/metadata/E950_tool_plan.json')['calls'][0],separators=(',',':'))+s[b:]
(R/'data/metadata/E950_capture_code.js.txt').open('xb').write(s.encode())
write('data/metadata/E950_version_lineage.json',dict(utc=now(),old_versions_preserved=True,new_exact_HTTP_HTTPS_institutional_path_predicate=True,old_code_bindings={f'tools/{n}':sha(f'tools/{n}')for n in names},capture_old_SHA256=sha('data/metadata/E946_capture_code.js.txt')))
print('E950 separate institutional URI scanners/window/driver/capture created; no query.')
