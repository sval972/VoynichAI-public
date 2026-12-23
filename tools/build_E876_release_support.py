from pathlib import Path
import sys,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import write,sha,now
adapters=[]
for name in ['issue_E875_launch_permit.py','record_E875_reading.py','run_E875_final.py','prepare_E875_reading.py']:
 source='tools/'+name;dest=source.replace('E875','E876');s=(R/source).read_text(encoding='utf8').replace('E875','E876');ast.parse(s,filename=dest);(R/dest).open('x',encoding='utf8').write(s);adapters.append(dict(source=source,source_SHA256=sha(source),destination=dest,destination_SHA256=sha(dest),literal_scope_rename_only=True))
write('data/metadata/E876_release_support_manifest.json',dict(utc=now(),adapters=adapters,before_actual_source_analysis_or_device_probe=True));print(json.dumps(dict(adapters=len(adapters))))
