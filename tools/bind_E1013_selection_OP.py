from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
s=read('data/metadata/E1010_input_spec.json');pins=['data/metadata/E1010_input_spec.json','results/E1009/v1/independent_audit.json']+[d[k] for d in s['inputs'].values() for k in ['path','receipt']]
write('data/metadata/E1013_selection_binding_supplement.json',dict(utc=now(),inputs=s['inputs'],selection_logical_SHA256=s['selection_logical_SHA256'],bindings={p:sha(p) for p in pins},scope='Metadata-only full original four-by-two membership verification; no coordinate or coverage computation'))
print('E1013 full original selection/receipt membership pins preserved; no geometric measurement.')
