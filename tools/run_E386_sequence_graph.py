from pathlib import Path
import sys,time,unittest,itertools,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E386_sequence_graph import solve
reg=load('data/metadata/E386_preregistration.json');verify_bindings(reg['bindings']);start=time.perf_counter()
s=unittest.defaultTestLoader.loadTestsFromName('tests.test_E386_sequence_graph');res=unittest.TextTestRunner().run(s);assert res.wasSuccessful() and res.testsRun==reg['fixture_count']
R=Path('results/E386/v1');assert not R.exists();R.mkdir(parents=True);dump(R/'fixtures.json',dict(tests=res.testsRun,failures=0,errors=0));counts={};index=0
with (R/'all_cases.jsonl').open('w',encoding='utf8') as f:
    for family in reg['cases']:
        n=family['n'];possible=list(itertools.combinations(range(n+1),2));local=0
        for state in itertools.product(family['states'],repeat=len(possible)):
            edges=[(a,b,label) for (a,b),label in zip(possible,state) if label!='absent'];r=solve(n,edges)
            f.write(json.dumps(dict(index=index,n=n,state=list(state),result=r),ensure_ascii=False,separators=(',',':'))+'\n');counts[r['reason']]=counts.get(r['reason'],0)+1;index+=1;local+=1
            if index%5000==0:dump(R/'checkpoint.json',dict(cases=index,seconds=time.perf_counter()-start));assert time.perf_counter()-start<reg['seconds_cap']
        assert local==family['cases']
caps=[]
for n,edges in [(0,[]),(1,[]),(1,[(0,1,'a'),(0,1,'b')]),(2,[(0,1,None),(1,2,'a'),(0,2,'a')]),(3,[(a,b,s) for a,b in itertools.combinations(range(4),2) for s in ('a','b')])]:
    total=solve(n,edges)['exact_route_count']
    for cap in sorted({0,1,max(0,total-1),total,total+1}):caps.append(dict(n=n,edges=edges,cap=cap,result=solve(n,edges,cap)))
dump(R/'cap_controls.json',caps);dump(R/'summary.json',dict(cases=index,reason_counts=counts,cap_controls=len(caps),seconds=time.perf_counter()-start,case_sha256=sha(R/'all_cases.jsonl')))
assert time.perf_counter()-start<reg['seconds_cap'] and sum(p.stat().st_size for p in R.rglob('*') if p.is_file())<reg['artifact_bytes_cap'];print(dict(cases=index,counts=counts,seconds=time.perf_counter()-start))
