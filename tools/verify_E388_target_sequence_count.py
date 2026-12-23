from pathlib import Path
import sys,time,json,itertools
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
reg=load('data/metadata/E388_preregistration.json');verify_bindings(reg['bindings']);check_guard('E388_target_sequence_count_producer_v1');start=time.perf_counter();R=Path('results/E388/v1');assert load(R/'fixtures.json')==dict(tests=10,failures=0,errors=0)
queries=[tuple(s) for length in range(5) for s in itertools.product(('a','b'),repeat=length)];assert [list(q) for q in queries]==reg['queries'];nonzero=0;total=0
with Path('results/E386/v1/all_cases.jsonl').open(encoding='utf8') as inp,(R/'all_counts.jsonl').open(encoding='utf8') as out:
    for i,line in enumerate(inp):
        source=json.loads(line);graph=source['result'];assert graph['status']=='COMPLETE' and len(graph['retained_routes'])==graph['exact_route_count'];words=[tuple(graph['ordered_edges'][j][2] for j in path if graph['ordered_edges'][j][2] is not None) for path in graph['retained_routes']];expected=[words.count(q) for q in queries];actual=json.loads(next(out));assert actual==dict(index=i,counts=expected) and sum(expected)==len(words);nonzero+=sum(v>0 for v in expected);total+=len(expected)
        if (i+1)%5000==0:dump(R/'independent_checkpoint.json',dict(graphs=i+1,seconds=time.perf_counter()-start));assert time.perf_counter()-start<reg['seconds_cap']
    assert not out.read()
s=load(R/'summary.json');assert s['graphs']==i+1==reg['graphs'] and s['counts']==total==reg['counts'] and s['nonzero_counts']==nonzero and s['counts_sha256']==sha(R/'all_counts.jsonl') and s['queries']==reg['queries']
assert time.perf_counter()-start<reg['seconds_cap'];dump(R/'independent_validation.json',dict(status='pass',graphs=i+1,all_counts=total,nonzero_counts=nonzero,all_graph_totals_exact=True,independent_complete_route_label_equality=True,no_production_counter_import=True,final_predictions=dict(C1='PASS',C2='PASS'),seconds=time.perf_counter()-start));print(dict(status='pass',counts=total,seconds=time.perf_counter()-start))
