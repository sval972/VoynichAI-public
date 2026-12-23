from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,local,now
assert local('data/metadata/E916_preregistration.json').exists();f=read('data/metadata/E915_code_freeze.json');rows=[]
for name in ['E915_named.py','E915_named_reference.py','E915_io.py','issue_E915_launch_permit.py']:
 old='tools/'+name;assert sha(old)==f['bindings'][old],old
 s=local(old).read_text(encoding='utf8').replace('E915','E916')
 if name in ['E915_named.py','E915_named_reference.py']:
  s=s.replace('diva-hisdb website','icdar2017 competition paper').replace("'download'","'more information'")
  s=s.replace('download_context','methods_context').replace('NO_COMPLETE_DOWNLOAD_CONTEXT','NO_COMPLETE_MORE_INFORMATION_CONTEXT')
  s=s.replace("p.path.rstrip('/')=='/main/hisdoc/diva-hisdb'","p.path.rstrip('/')in ['/main/hisdoc/diva-hisdb','/main/hisdoc/diva-hisdb.html']")
  s=s.replace("parsed.path.rstrip('/')=='/main/hisdoc/diva-hisdb'","parsed.path.rstrip('/')in ['/main/hisdoc/diva-hisdb','/main/hisdoc/diva-hisdb.html']")
  s=s.replace('CLOSED_E913_ROUTE_INELIGIBLE','CLOSED_WEBSITE_ROUTE_INELIGIBLE')
 if name=='E915_io.py':s=s.replace(";RAW='data/raw/annotation_metadata/E916/entity.bin'",'')
 target='tools/'+name.replace('E915','E916');ast.parse(s)
 with local(target).open('xb')as out:out.write(s.encode('utf8'))
 rows.append(dict(source=old,source_SHA256=sha(old),target=target,initial_SHA256=sha(target)))
write('data/metadata/E916_selector_derivation.json',dict(utc=now(),origin_freeze_SHA256=sha('data/metadata/E915_code_freeze.json'),files=rows,
 explicit_changes='target/context names, methods-context keys, both oldwebsite routes excluded; local-input schema added separately',
 old_sources_code_results_unchanged=True,no_semantic_source_selection_or_network=True))
print('E916 qualified-selector adapters instantiated; source-free local-input checks required next.')
