from pathlib import Path
import sys,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
a=read('results/E1068/v1/independent_audit.json');assert a['primary']is True and a['complete_ledgers_identical'];p=a['projection']['summary']['selected'];url=p['image_body_id']
subprocess.run([sys.executable,'-B','-X','utf8',str(R/'tools/lookup_source_history.py'),'--url',url,'--output','data/metadata/E1069_image_source_history.json'],cwd=R,check=True)
write('data/metadata/E1069_image_identity_pre_review.json',dict(utc=now(),url=url,declared_body_dimensions=[p['image_body_width'],p['image_body_height']],declared_canvas_dimensions=[p['canvas']['width'],p['canvas']['height']],canvas_id=p['canvas']['id'],canvas_index=p['canvas']['index'],raw_canvas_label=p['canvas']['label'],known_exposure='E1068exact selected pointer metadata only; no acquired image/decode/pixel view',parent_audit_SHA256=sha('results/E1068/v1/independent_audit.json')))
print('E1069 required exact image URL history saved; no request or pixel decode.')
