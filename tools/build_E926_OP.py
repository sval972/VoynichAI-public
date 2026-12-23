"""New versions only; original E917/E921/E925 code and failures unchanged."""
from pathlib import Path
import sys,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import local,read,write,sha,now
assert read('data/metadata/E926_preregistration.json')['before_implementation_or_access']
pairs=[('E925_io.py','E926_io.py'),('E925_clock.py','E926_clock.py'),('authorize_E925_call.py','authorize_E926_call.py'),('issue_E925_launch_permit.py','issue_E926_launch_permit.py'),('E917_contract.py','E926_contract.py'),('E917_reference.py','E926_reference.py')]
for old,new in pairs:
 s=local('tools/'+old).read_text(encoding='utf8').replace('E925','E926').replace('E917','E926')
 if old in ['E917_contract.py','E917_reference.py']:
  s=s.replace('[:8000]','[:16000]').replace('[8000:]','[16000:]')
 ast.parse(s)
 with local('tools/'+new).open('xb')as f:f.write(s.encode('utf8'))
s=local('data/metadata/E925_capture_code.js.txt').read_text(encoding='utf8').replace('E925','E926')
start=s.index('const args=');end=s.index(';',start)+1
s=s[:start]+'const args='+json.dumps(read('data/metadata/E926_tool_plan.json')['calls'][0],separators=(',',':'))+';'+s[end:]
with local('data/metadata/E926_capture_code.js.txt').open('xb')as f:f.write(s.encode('utf8'))
write('data/metadata/E926_version_lineage.json',dict(utc=now(),old_versions_unchanged=True,new_window_16000_and_exact_open=True,no_old_source_window_or_tail_read=True,old_code_bindings={p:sha(p)for p in ['tools/'+x[0]for x in pairs]+['data/metadata/E925_capture_code.js.txt']}))
print('E926 prospective IO/window/capture versions created, no source access.')
