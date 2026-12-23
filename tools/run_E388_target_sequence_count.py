from pathlib import Path
import sys,time,json,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E388_target_sequence_count import count
reg=load('data/metadata/E388_preregistration.json');verify_bindings(reg['bindings']);start=time.perf_counter();res=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromName('tests.test_E388_target_sequence_count'));assert res.wasSuccessful() and res.testsRun==10
R=Path('results/E388/v1');assert not R.exists();R.mkdir(parents=True);dump(R/'fixtures.json',dict(tests=10,failures=0,errors=0));queries=reg['queries'];total=0;nonzero=0
with Path('results/E386/v1/all_cases.jsonl').open(encoding='utf8') as inp,(R/'all_counts.jsonl').open('w',encoding='utf8') as out:
    for i,line in enumerate(inp):
        c=json.loads(line);n=c['n'];edges=c['result']['ordered_edges'];values=[count(n,edges,q) for q in queries];assert all(v>=0 for v in values) and sum(values)==c['result']['exact_route_count'];out.write(json.dumps(dict(index=i,counts=values),separators=(',',':'))+'\n');total+=len(values);nonzero+=sum(v>0 for v in values)
        if (i+1)%5000==0:dump(R/'checkpoint.json',dict(graphs=i+1,counts=total,seconds=time.perf_counter()-start));assert time.perf_counter()-start<reg['seconds_cap']
assert i+1==reg['graphs'] and total==reg['counts'];dump(R/'summary.json',dict(graphs=i+1,counts=total,nonzero_counts=nonzero,queries=queries,counts_sha256=sha(R/'all_counts.jsonl'),seconds=time.perf_counter()-start));assert time.perf_counter()-start<reg['seconds_cap'] and sum(p.stat().st_size for p in R.rglob('*') if p.is_file())<reg['artifact_bytes_cap'];print(dict(graphs=i+1,counts=total,seconds=time.perf_counter()-start))
