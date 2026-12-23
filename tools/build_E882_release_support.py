from pathlib import Path
import sys,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import write,sha,now
rows=[]
for name in ['issue_E878_launch_permit.py','run_E878_final.py','prepare_E878_reading.py','record_E878_reading.py']:
 src='tools/'+name;dst=src.replace('E878','E882');s=(R/src).read_text(encoding='utf8').replace('E878','E882');ast.parse(s);(R/dst).open('x',encoding='utf8').write(s);rows.append(dict(source=src,source_SHA256=sha(src),destination=dst,destination_SHA256=sha(dst),literal_scope_rename_only=True))
write('data/metadata/E882_release_support_manifest.json',dict(utc=now(),adapters=rows,before_actual_OS_version_queries=True));print(json.dumps(dict(adapters=len(rows))))
