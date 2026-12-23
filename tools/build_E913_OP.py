from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,local,now
assert local('data/metadata/E913_preregistration.json').exists()
f=read('data/metadata/E906_code_freeze.json');rows=[]
for name in ['E906_io.py','E906_request.py','E906_pipeline.py','E906_owned_child.py','issue_E906_launch_permit.py','E906_extract.py']:
 old='tools/'+name;assert sha(old)==f['bindings'][old],old
 s=local(old).read_text(encoding='utf8').replace('E906','E913').replace('item_metadata/E913','annotation_metadata/E913')
 if name=='E906_request.py':
  s=s.replace('bounded selected Millspaugh item metadata research','bounded annotation source metadata research').replace('application/json','text/html')
  s=s.replace("if response.headers.get('Content-Encoding'", "if response.headers.get_content_charset()not in [None,'utf-8','UTF-8']:raise ValueError('declared charset')\n    if response.headers.get('Content-Encoding'")
 if name=='E906_extract.py':
  s=s.replace('4194304','2097152').replace('SELECTED_ITEM_METADATA_ONLY','ANNOTATION_ROUTE_HTML_METADATA')
 if name=='E906_pipeline.py':
  s=s.replace("actors=[child(","begin=time.monotonic()\n    actors=[child(")
  s=s.replace("for role in ['producer','reference']:\n            output", "for role in ['producer','reference']:\n            left=100-(time.monotonic()-begin)\n            if left<=0:break\n            output")
  s=s.replace("r['parser_timeout'],BASE", "min(r['parser_timeout'],left),BASE")
  s=s.replace("dict(utc=now(),actors=actors,", "dict(utc=now(),seconds=time.monotonic()-begin,deadline=100,actors=actors,")
 target='tools/'+name.replace('E906','E913');ast.parse(s)
 with local(target).open('xb')as out:out.write(s.encode('utf8'))
 rows.append(dict(source=old,source_SHA256=sha(old),target=target,initial_SHA256=sha(target)))
write('data/metadata/E913_derivation.json',dict(utc=now(),origin_freeze_SHA256=sha('data/metadata/E906_code_freeze.json'),files=rows,
 explicit_changes='new exactURL/HTML MIME+UTF8charset/2MiB/rawnamespace/total100s/parser20s/newHTMLselectors',
 old_code_scopes_results_unchanged=True,no_actual_request_or_HTML_parse=True))
print('E913 bounded request/controller adapters instantiated; no request.')
