from pathlib import Path
import sys,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import write,sha,now
adapters=[]
for name in ['issue_E874_launch_permit.py','record_E874_reading.py']:
 source='tools/'+name;dest=source.replace('E874','E875');s=(R/source).read_text(encoding='utf8').replace('E874','E875');ast.parse(s,filename=dest);(R/dest).open('x',encoding='utf8').write(s);adapters.append(dict(source=source,source_SHA256=sha(source),destination=dest,destination_SHA256=sha(dest),literal_scope_rename_only=True))
write('data/metadata/E875_release_support_manifest.json',dict(utc=now(),adapters=adapters,before_actual_target_imports=True));print(json.dumps(dict(adapters=len(adapters))))
