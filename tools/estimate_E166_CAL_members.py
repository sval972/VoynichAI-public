from pathlib import Path
import sys,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
p=Path('experiments/E166_member_estimates_v1.json');assert not p.exists();cohort=load('results/E159/v1/selected_cohort.json');CAL=[z for z in cohort if z['role']=='CAL'];assert len(CAL)==2;rows=[]
for z in CAL:
 for kind in ('XML_entry','JPEG_entry'):
  e=z['source'][kind];rows.append(dict(documentary_key=z['exact_documentary_key'],role=z['role'],kind=kind,path=e['path'],compressed_bytes=e['compressed_bytes'],source_bytes=e['bytes'],maximum_reserved_range_bytes=e['compressed_bytes']+len(e['path'].encode('utf-8' if e['flags']&2048 else 'cp437'))+65535+30))
dump(p,dict(scope='metadata-only bounds, no CAL content or pixels loaded',cohort_sha256=sha('results/E159/v1/selected_cohort.json'),members=rows,logical_requests=8,maximum_reserved_range_bytes=sum(z['maximum_reserved_range_bytes'] for z in rows),decompressed_source_bytes=sum(z['source_bytes'] for z in rows),all_source_exposure_flags_unchanged=True));print(load(p))
