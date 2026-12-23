from pathlib import Path
import sys,time,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E394_rendering_oracle import shapes,oracle,decision
reg=load('data/metadata/E394_preregistration.json');verify_bindings(reg['bindings']);check_guard('E394_layered_rendering_producer_v1');start=time.perf_counter();R=Path('results/E394/v1');assert load(R/'fixtures.json')==dict(tests=14,failures=0,errors=0);keyshapes=shapes();cases=0;total=0;reasons={}
with (R/'all_cases.jsonl').open(encoding='utf8') as f:
    for mask in range(256):
        points=[(i%4,i//4) for i in range(8) if mask&(1<<i)]
        for i,a in enumerate(keyshapes):
            for j,b in enumerate(keyshapes):
                for gi,gaps in enumerate(reg['gap_laws']):
                    paths=oracle(points,{'a':a,'b':b},gaps);dd=decision(paths);expected=dict(status='COMPLETE',exact_rendering_count=len(paths),proven_rendering_count_lower_bound=len(paths),graph_construction_complete=True,renderings=paths,retained_sequences_exhaustive=True,**dd);actual=json.loads(next(f));assert actual==dict(mask=mask,key=[i,j],gap_law=gi,result=expected);cases+=1;total+=len(paths);reasons[dd['reason']]=reasons.get(dd['reason'],0)+1
                    if cases%2048==0:dump(R/'independent_checkpoint.json',dict(cases=cases,seconds=time.perf_counter()-start));assert time.perf_counter()-start<reg['seconds_cap']
    assert not f.read()
controls=load(R/'cap_controls.json');assert len(controls)==27;censored=0
for c in controls:
    pts=[(i%4,i//4) for i in range(8) if c['mask']&(1<<i)];paths=oracle(pts,{'a':keyshapes[0],'b':keyshapes[0]},[-1,0,1]);d=c['result'];assert all(p in paths for p in d['renderings']) and len(d['renderings'])==len({json.dumps(p) for p in d['renderings']}) and d['proven_rendering_count_lower_bound']<=len(paths)
    if c['kind']=='route':assert d['graph_construction_complete'] and d['exact_rendering_count']==len(paths) and len(d['renderings'])==min(c['cap'],len(paths)) and (d['status']=='COMPLETE')==(len(paths)<=c['cap'])
    else:
        assert d['graph_construction_complete']==(d['exact_rendering_count'] is not None)
        if d['graph_construction_complete']:assert d['exact_rendering_count']==len(paths) and d['renderings']==paths
    if d['status']=='CENSORED':censored+=1;assert d['refused'] and d['supported_sequence'] is None and not d['retained_sequences_exhaustive'] and d['reason']=='CENSORED'
    else:
        dd=decision(paths);assert all(d[k]==v for k,v in dd.items()) and d['renderings']==paths
h=load(R/'huge_alias_fixture.json');assert h['exact_rendering_count']==2**100 and len(h['retained_routes'])==3 and h['status']=='CENSORED' and h['supported_sequence'] is None and h['refused'];assert len(h['states'])==101 and len(h['edges'])==200
s=load(R/'summary.json');assert s['cases']==cases==49152 and s['all_renderings']==total and s['route_controls']==18 and s['state_controls']==9;pred=dict(Q1='PASS',Q2='PASS',Q3='PASS');dump(R/'independent_validation.json',dict(status='pass',cases=cases,all_renderings=total,decision_counts=reasons,cap_controls=27,censored_controls=censored,huge_alias_exact_count=2**100,final_predictions=pred,independent_explicit_layers_without_frontier_pruning_or_state_merging=True,no_production_decoder_import=True,seconds=time.perf_counter()-start));print(dict(status='pass',cases=cases,renderings=total,decision_counts=reasons,seconds=time.perf_counter()-start))
