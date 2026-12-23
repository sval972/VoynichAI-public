from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,local,now
assert local('data/metadata/E915_preregistration.json').exists();f=read('data/metadata/E913_code_freeze.json');rows=[]
names=['E913_io.py','E913_request.py','E913_pipeline.py','E913_owned_child.py','issue_E913_launch_permit.py',
 'E913_extract.py','E913_producer.py','E913_reference.py','final_E913.py','prepare_E913_reading.py','record_E913_reading.py']
for name in names:
 old='tools/'+name;assert sha(old)==f['bindings'][old],old
 s=local(old).read_text(encoding='utf8').replace('E913','E915')
 if name in ['E913_producer.py','E913_reference.py']:
  s=s.replace("'h3'","'h3','h4'").replace('def normalize(raw):','def base_normalize(raw):')
  target_module='E915_named'if name=='E913_producer.py'else'E915_named_reference'
  s+='\nfrom tools.'+target_module+' import analyze\ndef normalize(raw):\n m=base_normalize(raw)\n m["secondary_generic_prediction_ignored"]=m["prediction_pass"]\n m.update(analyze(m))\n m["prediction_pass"]=m["named_prediction_pass"]\n return m\n'
 if name in ['E913_extract.py','final_E913.py']:s=s.replace('ANNOTATION_ROUTE_HTML_METADATA','NAMED_WEBSITE_HTML_METADATA')
 if name=='final_E913.py':
  s=s.replace('DECLARED_ANNOTATION_ROUTE_METADATA_ONLY','NAMED_WEBSITE_ANCHOR_METADATA_ONLY').replace('NOT_READY_DECLARED_ROUTE_UNAVAILABLE','NOT_READY_SELECTED_PAGE_UNAVAILABLE')
  s=s.replace('DOCUMENTARY_ANNOTATION_RELEASE_LEADS_ONLY','NAMED_WEBSITE_POINTER_ONLY').replace('HTML_METADATA_NO_COMPLETE_LEAD_SET','NO_UNAMBIGUOUS_ELIGIBLE_NAMED_POINTER')
 target='tools/'+name.replace('E913','E915');ast.parse(s)
 with local(target).open('xb')as out:out.write(s.encode('utf8'))
 rows.append(dict(source=old,source_SHA256=sha(old),target=target,initial_SHA256=sha(target)))
write('data/metadata/E915_derivation.json',dict(utc=now(),origin_freeze_SHA256=sha('data/metadata/E913_code_freeze.json'),files=rows,
 explicit_changes='new exactURL/scope/H4sourceblock/new separate named-context predicate; old genericmetadata secondaryignored',
 old_code_scopes_results_and_source_absences_unchanged=True,no_request_or_actual_HTML_parse=True))
print('E915 hash-bound HTTP/HTML adapters instantiated; named-first-anchor selectors still require qualification.')
