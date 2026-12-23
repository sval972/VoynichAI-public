from pathlib import Path
import sys,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import write,sha,now
adapters=[]
for name in ['issue_E877_launch_permit.py','run_E877_final.py','prepare_E877_reading.py','record_E877_reading.py']:
 src='tools/'+name;dst=src.replace('E877','E878');body=(R/src).read_text(encoding='utf8').replace('E877','E878');ast.parse(body);(R/dst).open('x',encoding='utf8').write(body);adapters.append(dict(source=src,source_SHA256=sha(src),destination=dst,destination_SHA256=sha(dst),literal_scope_rename_only=True))
write('data/metadata/E878_release_support_manifest.json',dict(utc=now(),adapters=adapters,before_actual_metadata_workers=True));print(json.dumps(dict(adapters=len(adapters))))
