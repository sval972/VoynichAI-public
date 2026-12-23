from pathlib import Path
import sys,time,json,gzip
from fractions import Fraction as F
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
reg=load('data/metadata/E389_preregistration.json');verify_bindings(reg['bindings']);check_guard('E389_partition_diagnostics_producer_v1');start=time.perf_counter();R=Path('results/E389/v1');assert load(R/'fixtures.json')==dict(tests=17,failures=0,errors=0)
def records(p):
    with gzip.open(p,'rt',encoding='utf8') as f:return [json.loads(s) for s in f]
cases=records('results/E387/cases/positive_cases.jsonl.gz');reads=records('results/E387/v1/all_positive_interval_graphs.jsonl.gz');actual=load(R/'all_partition_records.json');selected=load(R/'selective_pattern_records.json');patterns={}
with gzip.open('results/E387/v1/base_normalized_patterns.jsonl.gz','rt',encoding='utf8') as f:
    for line in f:
        p=json.loads(line)
        if str(p['id']) in selected:patterns[str(p['id'])]=p
assert patterns==selected;seen=set();expected=[];route_total=0
for case,read,rec in zip(cases,reads,actual,strict=True):
    graph=read['read']['graph'];assert graph['status']=='COMPLETE' and len(graph['retained_routes'])==graph['exact_route_count'];spans_to_ids={(a,b):sid for a,b,sid in read['read']['intervals']};rr=[]
    for ri,path in enumerate(graph['retained_routes']):
        spans=[graph['ordered_edges'][i] for i in path if graph['ordered_edges'][i][2] is not None];word=[s[2] for s in spans];pids=[spans_to_ids[a,b] for a,b,label in spans];seen.update(map(str,pids));owners=[];truth=[];ids=[[] for s in spans]
        for j,(x,y) in enumerate(case['points']):
            ts=[i for i,p in enumerate(case['placements']) if p['span'][0]<=x<p['span'][1]];rs=[i for i,(a,b,label) in enumerate(spans) if a<=x<b];assert len(ts)==len(rs)==1;truth.append(ts[0]);owners.append(rs[0]);ids[rs[0]].append(j)
        assert all(ids);moved=[j for j in range(len(owners)) if owners[j]!=truth[j]];part=dict(pixel_ids_per_unit=ids,ordinal_owners=owners,reassigned_pixel_ids=moved,reassigned_foreground_pixels=len(moved),same_as_source_ownership=owners==truth)
        fractions=[F(*patterns[str(sid)]['scores'][span[2]]) for span,sid in zip(spans,pids)];s=sum(fractions);mean=s/len(fractions);minimum=min(fractions);qual=dict(unit_scores=[[v.numerator,v.denominator] for v in fractions],sum=[s.numerator,s.denominator],mean=[mean.numerator,mean.denominator],minimum=[minimum.numerator,minimum.denominator]);rr.append(dict(route_index=ri,nonblank_spans=spans,emitted_sequence=word,same_as_source_sequence=word==case['supplied_sequence'],pattern_ids=pids,partition=part,quality=qual))
    matched=[r for r in rr if r['same_as_source_sequence']];maximum=max((F(*r['quality']['mean']) for r in matched),default=None);maxima=[r['route_index'] for r in matched if F(*r['quality']['mean'])==maximum];target=len(matched)
    e=dict(id=case['id'],threshold=case['threshold'],family=case['family'],supplied_sequence=case['supplied_sequence'],source_foreground_pixels=len(case['points']),graph_route_count=graph['exact_route_count'],exact_target_count=target,unique_supported_true_spelling=bool(rr) and target==len(rr),distinct_ownership_vectors=len(set(tuple(r['partition']['ordinal_owners']) for r in rr)),has_nontruth_ownership=any(not r['partition']['same_as_source_ownership'] for r in matched),maximum_true_sequence_mean=[maximum.numerator,maximum.denominator] if maximum is not None else None,maximal_route_indices=maxima,nontruth_maximum_tie=any(not rr[i]['partition']['same_as_source_ownership'] for i in maxima) and any(rr[i]['partition']['same_as_source_ownership'] for i in maxima),routes=rr);assert e==rec;expected.append(e);route_total+=len(rr)
assert seen==set(patterns) and len(expected)==207
summary=[]
for t in [100,130,160]:
    es=[r for r in expected if r['threshold']==t];summary.append(dict(threshold=t,cases=len(es),all_graph_routes=sum(r['graph_route_count'] for r in es),all_target_routes=sum(r['exact_target_count'] for r in es),unique_supported_true_spelling=sum(r['unique_supported_true_spelling'] for r in es),ambiguous_cases=sum(r['graph_route_count']>1 for r in es),ambiguous_with_nontruth_ownership=sum(r['graph_route_count']>1 and r['has_nontruth_ownership'] for r in es),nontruth_maximum_tie_cases=sum(r['nontruth_maximum_tie'] for r in es),all_distinct_ownership_vectors=sum(r['distinct_ownership_vectors'] for r in es),nontruth_routes=sum(not s['partition']['same_as_source_ownership'] for r in es for s in r['routes'])))
s=load(R/'summary.json');assert s['transfer']==summary and s['all_routes']==route_total and s['selective_patterns']==len(patterns);primary=next(s for s in summary if s['threshold']==130);pred=dict(D1='PASS',D2='PASS' if primary['unique_supported_true_spelling']==69 else 'FAIL',D3='PASS' if primary['ambiguous_cases']==primary['ambiguous_with_nontruth_ownership']==35 else 'FAIL',D4='PASS' if primary['nontruth_maximum_tie_cases']>=1 else 'FAIL');old=load(R/'predictions.json');assert old['D1']=='PENDING_INDEPENDENT' and all(old[k]==v for k,v in pred.items() if k!='D1');assert time.perf_counter()-start<reg['seconds_cap'];dump(R/'independent_validation.json',dict(status='pass',all_cases=len(expected),all_routes=route_total,all_pixel_assignments_and_scores_exact=True,selective_patterns=len(patterns),final_predictions=pred,independent_pixel_per_point_assignment=True,no_production_diagnostic_or_counter_import=True,seconds=time.perf_counter()-start));print(dict(status='pass',predictions=pred))
