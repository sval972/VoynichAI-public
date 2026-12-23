from pathlib import Path
from itertools import combinations,product
import sys,subprocess,json,hashlib
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.imaging.minimax_pixel_path import minimax_path
from tools.E552_simple_path_oracle import enumerate_paths
p=load('data/metadata/E552_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E552/qualification');out.mkdir(parents=True,exist_ok=False);q=subprocess.run([sys.executable,'-m','unittest','tests.test_minimax_pixel_path'],capture_output=True,text=True);(out/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 12 tests' in q.stderr;oracle={(a,b,c):enumerate_paths(a,b,c) for a,b in combinations(range(6),2) for c in [4,8]};count=0;digest=hashlib.sha256()
with (out/'complete_ternary_cases.jsonl').open('xb') as file:
    for index,values in enumerate(product(range(3),repeat=6)):
        image=np.array(values,dtype=np.int32).reshape(2,3)
        for a,b in combinations(range(6),2):
            for c in [4,8]:
                result=minimax_path(image,[a%3,a//3],[b%3,b//3],c);expected=min(max(values[n] for n in path) for path in oracle[a,b,c]);assert result['bottleneck']==expected and max(values[y*3+x] for x,y in result['path'])==expected
                for left,right in zip(result['path'],result['path'][1:]):
                    dx,dy=abs(left[0]-right[0]),abs(left[1]-right[1]);assert max(dx,dy)==1 and (c==8 or dx+dy==1)
                line=(json.dumps([index,c,a,b,result['bottleneck']],separators=(',',':'))+'\n').encode();file.write(line);digest.update(line);count+=1
assert count==p['complete_ternary_cases'];dump(out/'summary.json',dict(status='pass',fixtures=12,complete_cases=count,case_stream_SHA256=digest.hexdigest(),oracle='ALL_SIMPLE_PATHS_MINIMUM_OF_MAX_COST',production_path_or_neighbor_logic_used_by_oracle=False,identical_pixels_cannot_distinguish_absent_from_erased_connector=True,no_native_statistics_or_views=True))
