from pathlib import Path
import sys,time,json,gzip
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E394_layered_rendering import decode
reg=load('data/metadata/E394_preregistration.json');verify_bindings(reg['bindings']);verify_bindings(load('data/metadata/E394_retention_replay_freeze.json')['bindings']);start=time.perf_counter();R=Path('results/E394/v1');p=R/'all_full_graphs.jsonl.gz';assert not p.exists();shapes=[[(i%2,i//2) for i in range(4) if mask&(1<<i)] for mask in range(16) if mask&5 and mask&10 and mask&3];count=0
with gzip.open(p,'wt',encoding='utf8',newline='\n') as f:
    for mask in range(256):
        pts=[(i%4,i//4) for i in range(8) if mask&(1<<i)]
        for i,a in enumerate(shapes):
            for j,b in enumerate(shapes):
                for gi,gaps in enumerate(reg['gap_laws']):
                    d=decode(pts,{'a':a,'b':b},gaps,reg['route_cap'],reg['state_cap']);f.write(json.dumps(dict(mask=mask,key=[i,j],gap_law=gi,graph=d),separators=(',',':'))+'\n');count+=1
                    if count%2048==0:dump(R/'retention_checkpoint.json',dict(cases=count,seconds=time.perf_counter()-start));assert time.perf_counter()-start<reg['seconds_cap']
assert count==49152 and sum(p.stat().st_size for p in R.rglob('*') if p.is_file())<reg['artifact_bytes_cap'];dump(R/'retention_replay.json',dict(status='generated',cases=count,seconds=time.perf_counter()-start,scientific_code_and_original_results_unchanged=True));print(dict(full_graphs=count,seconds=time.perf_counter()-start))
