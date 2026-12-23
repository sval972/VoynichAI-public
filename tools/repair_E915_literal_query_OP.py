from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,local,now
g=read('logs/storage_resume_2026_10_03/OP_E915_qualification_v1_guard.json');assert g['worker_returncode']==1 and not g['stop_reason']and not g['storage_events']
assert local('results/E915/v1/qualification').exists()and not list(local('results/E915/v1/qualification').iterdir())and not local('results/E915/v1/run').exists()
rows=[]
for name in ['E915_named.py','E915_named_reference.py','qualify_E915.py']:
 source='tools/'+name;raw=local(source).read_bytes();saved='tools/'+name.removesuffix('.py')+'_v1_empty_query_failure.py.bin'
 with local(saved).open('xb')as f:f.write(raw)
 s=raw.decode('utf8')
 if name=='E915_named.py':s=s.replace('    normal=normal and all(',"    normal=normal and '?'not in unescape(raw)and '#'not in unescape(raw)\n    normal=normal and all(")
 elif name=='E915_named_reference.py':s=s.replace('    if allowed:\n     for label',"    allowed=allowed and '?'not in html.unescape(href)and '#'not in html.unescape(href)\n    if allowed:\n     for label")
 else:s=s.replace("Q=io.BASE+'/qualification';","Q=io.BASE+'/qualification/v2';")
 ast.parse(s);local(source).write_bytes(s.encode('utf8'));rows.append(dict(source=source,preserved=saved,old_SHA256=sha(saved),new_SHA256=sha(source)))
write('data/metadata/E915_pre_source_empty_query_counterexample.json',dict(utc=now(),failed_guard='OP_E915_qualification_v1',
 case='unsafe_https://owned.invalid/x?',registered_expected_prediction=False,both_v1_actual_predictions=True,
 cause='Shared urllib.urljoin drops empty query delimiter before resolved-URL checks',
 correction='Check HTML-decoded literal href for query/fragment delimiters before URI normalization',
 original_qualification_directory_exists_but_no_files_at_failure=True,versions=rows,
 source_body_access_or_request=False,protocol_and_known_answer_cases_unchanged=True,
 no_actual_source_rerun_or_new_P0_partial=True))
print('Empty-query known-answer failure and original versions retained; literal safety fixed before source.')
