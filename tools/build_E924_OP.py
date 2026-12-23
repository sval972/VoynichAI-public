"""New prospective versions; do not read any old source wrapper/window."""
from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import local,read,write,sha,now
assert read('data/metadata/E924_preregistration.json')['before_implementation_or_search']
names=['E920_clock.py','authorize_E920_call.py','issue_E920_launch_permit.py','prepare_E920_reading.py','record_E920_reading.py','E920_worker.py','E920_io.py','E920_driver.py','E920_contract.py','E920_reference.py','final_E920.py','qualify_E920.py','freeze_E920.py']
for name in names:
 s=local('tools/'+name).read_text(encoding='utf8').replace('E920','E924')
 if name=='E920_contract.py':s=s.replace("if 'dibco'not in url.split('/',3)[3].lower():continue","if '2009'not in url.split('/',3)[3]:continue")
 if name=='E920_reference.py':s=s.replace("if 'dibco'not in window[start:end].lower():continue","if '2009'not in window[start:end]:continue")
 if name=='qualify_E920.py':
  s=s.replace('H-DIBCO-2016','H-DIBCO-2009').replace("('no_name',url.replace('dibco','other'))","('no_year',url.replace('2009','2010'))").replace("'x'*236+'dibco'","'x'*237+'2009'")
 if name=='freeze_E920.py':s=s.replace('OP_E924_binarization_preparation_v1','OP_E924_methods_preparation_v1')
 ast.parse(s)
 with local('tools/'+name.replace('E920','E924')).open('xb')as f:f.write(s.encode('utf8'))
s=local('data/metadata/E920_capture_code.js.txt').read_text(encoding='utf8').replace('E920','E924')
old='site:vc.ee.duth.gr DIBCO ground truth training handwritten';new='site:vc.ee.duth.gr \\"DIBCO 2009\\" \\"ground truth\\" \\"evaluation\\"'
# Exact JSON escaping in a JavaScript string literal, not shell interpolation.
import json
s=s.replace(json.dumps(old),json.dumps(read('data/metadata/E924_tool_plan.json')['calls'][0]['search_query'][0]['q']))
with local('data/metadata/E924_capture_code.js.txt').open('xb')as f:f.write(s.encode('utf8'))
write('data/metadata/E924_version_lineage.json',dict(utc=now(),old_versions_preserved=True,new_path_predicate='literal2009_in_path_not_DIBCO_name',new_exact_query=True,no_old_source_body_window_or_tail_read=True,old_code_bindings={p:sha(p)for p in ['tools/'+n for n in names]+['data/metadata/E920_capture_code.js.txt']}))
print('E924 separate prospective locator/capture/driver versions created; no search or source read.')
