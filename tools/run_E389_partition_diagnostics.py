from pathlib import Path
import sys,time,json,gzip,unittest
from fractions import Fraction as F
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E388_target_sequence_count import count
from tools.E389_partition_diagnostics import partition,quality
reg=load('data/metadata/E389_preregistration.json');verify_bindings(reg['bindings']);start=time.perf_counter();suite=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromName(s) for s in ['tests.test_E388_target_sequence_count','tests.test_E389_partition_diagnostics']]);res=unittest.TextTestRunner().run(suite);assert res.wasSuccessful() and res.testsRun==17
def records(p):
    with gzip.open(p,'rt',encoding='utf8') as f:return [json.loads(s) for s in f]
cases=records('results/E387/cases/positive_cases.jsonl.gz');reads=records('results/E387/v1/all_positive_interval_graphs.jsonl.gz');assert len(cases)==len(reads)==207;needed=set()
for read in reads:
    graph=read['read']['graph'];lookup={(a,b):sid for a,b,sid in read['read']['intervals']}
    for path in graph['retained_routes']:
        for edge in path:
            a,b,label=graph['ordered_edges'][edge]
            if label is not None:needed.add(lookup[a,b])
patterns={}
with gzip.open('results/E387/v1/base_normalized_patterns.jsonl.gz','rt',encoding='utf8') as f:
    for line in f:
        p=json.loads(line)
        if p['id'] in needed:patterns[p['id']]=p
assert set(patterns)==needed
R=Path('results/E389/v1');assert not R.exists();R.mkdir(parents=True);dump(R/'fixtures.json',dict(tests=17,failures=0,errors=0));results=[]
for index,(case,read) in enumerate(zip(cases,reads)):
    graph=read['read']['graph'];assert graph['status']=='COMPLETE' and len(graph['retained_routes'])==graph['exact_route_count'];lookup={(a,b):sid for a,b,sid in read['read']['intervals']};routes=[]
    for ri,path in enumerate(graph['retained_routes']):
        spans=[graph['ordered_edges'][i] for i in path if graph['ordered_edges'][i][2] is not None];word=[s[2] for s in spans];links=[lookup[a,b] for a,b,label in spans];values=[patterns[sid]['scores'][span[2]] for span,sid in zip(spans,links)]
        routes.append(dict(route_index=ri,nonblank_spans=spans,emitted_sequence=word,same_as_source_sequence=word==case['supplied_sequence'],pattern_ids=links,partition=partition(case['points'],case['placements'],spans),quality=quality(values)))
    matching=[r for r in routes if r['same_as_source_sequence']];target=count(read['read']['size'][0],graph['ordered_edges'],case['supplied_sequence']);assert target==len(matching)
    maximum=max((F(*r['quality']['mean']) for r in matching),default=None);maxima=[r['route_index'] for r in matching if F(*r['quality']['mean'])==maximum]
    rec=dict(id=case['id'],threshold=case['threshold'],family=case['family'],supplied_sequence=case['supplied_sequence'],source_foreground_pixels=len(case['points']),graph_route_count=graph['exact_route_count'],exact_target_count=target,unique_supported_true_spelling=bool(routes) and target==len(routes),distinct_ownership_vectors=len({tuple(r['partition']['ordinal_owners']) for r in routes}),has_nontruth_ownership=any(not r['partition']['same_as_source_ownership'] for r in matching),maximum_true_sequence_mean=[maximum.numerator,maximum.denominator] if maximum is not None else None,maximal_route_indices=maxima,nontruth_maximum_tie=any(not routes[i]['partition']['same_as_source_ownership'] for i in maxima) and any(routes[i]['partition']['same_as_source_ownership'] for i in maxima),routes=routes);results.append(rec);dump(R/'checkpoint.json',dict(cases=index+1,seconds=time.perf_counter()-start));assert time.perf_counter()-start<reg['seconds_cap']
dump(R/'all_partition_records.json',results);dump(R/'selective_pattern_records.json',{str(k):v for k,v in patterns.items()});summary=[]
for t in [100,130,160]:
    rr=[r for r in results if r['threshold']==t];summary.append(dict(threshold=t,cases=len(rr),all_graph_routes=sum(r['graph_route_count'] for r in rr),all_target_routes=sum(r['exact_target_count'] for r in rr),unique_supported_true_spelling=sum(r['unique_supported_true_spelling'] for r in rr),ambiguous_cases=sum(r['graph_route_count']>1 for r in rr),ambiguous_with_nontruth_ownership=sum(r['graph_route_count']>1 and r['has_nontruth_ownership'] for r in rr),nontruth_maximum_tie_cases=sum(r['nontruth_maximum_tie'] for r in rr),all_distinct_ownership_vectors=sum(r['distinct_ownership_vectors'] for r in rr),nontruth_routes=sum(not s['partition']['same_as_source_ownership'] for r in rr for s in r['routes'])))
p=next(s for s in summary if s['threshold']==130);pred=dict(D1='PENDING_INDEPENDENT',D2='PASS' if p['unique_supported_true_spelling']==69 else 'FAIL',D3='PASS' if p['ambiguous_cases']==p['ambiguous_with_nontruth_ownership']==35 else 'FAIL',D4='PASS' if p['nontruth_maximum_tie_cases']>=1 else 'FAIL');dump(R/'summary.json',dict(transfer=summary,selective_patterns=len(patterns),all_routes=sum(r['graph_route_count'] for r in results),seconds=time.perf_counter()-start));dump(R/'predictions.json',pred);assert time.perf_counter()-start<reg['seconds_cap'] and sum(p.stat().st_size for p in R.rglob('*') if p.is_file())<reg['artifact_bytes_cap'];print(dict(summary=summary,predictions=pred))
