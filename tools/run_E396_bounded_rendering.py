from pathlib import Path
import sys,time,json,gzip,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E396_bounded_layered_rendering import decode
reg=load('data/metadata/E396_preregistration.json');verify_bindings(reg['bindings']);start=time.perf_counter();r=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromName('tests.test_E396_bounded_layered_rendering'));assert r.wasSuccessful() and r.testsRun==15
R=Path('results/E396/v1');assert not R.exists();R.mkdir(parents=True);dump(R/'fixtures.json',dict(tests=15,failures=0,errors=0));shapes=[[(i%2,i//2) for i in range(4) if m&(1<<i)] for m in range(16) if m&5 and m&10 and m&3];cases=0;total=0
def compact(d):
    records=[]
    for path,cost in zip(d['retained_routes'],d['retained_route_costs']):records.append(dict(layers=[[d['candidates'][d['edges'][ei][2]][k] for k in ['label','start','end']] for ei in path],error=cost))
    return dict(status=d['status'],exact_rendering_count=d['exact_rendering_count'],proven_rendering_count_lower_bound=d['proven_rendering_count_lower_bound'],graph_construction_complete=d['graph_construction_complete'],renderings=sorted(records,key=lambda r:r['layers']),retained_sequences=d['retained_sequences'],retained_sequences_exhaustive=d['retained_sequences_exhaustive'],supported_sequence=d['supported_sequence'],refused=d['refused'],reason=d['reason'])
with (R/'all_cases.jsonl').open('w',encoding='utf8',newline='\n') as compactfile,gzip.open(R/'all_full_graphs.jsonl.gz','wt',encoding='utf8',newline='\n') as full:
    for mask in range(256):
        pts=[(i%4,i//4) for i in range(8) if mask&(1<<i)]
        for i,a in enumerate(shapes):
            for j,b in enumerate(shapes):
                for gi,gaps in enumerate(reg['gap_laws']):
                    for budget in reg['budgets']:
                        d=decode(pts,{'a':a,'b':b},gaps,budget,reg['route_cap'],reg['state_cap']);assert d['status']=='COMPLETE';ids=dict(mask=mask,key=[i,j],gap_law=gi,budget=budget);compactfile.write(json.dumps(dict(**ids,result=compact(d)),separators=(',',':'))+'\n');full.write(json.dumps(dict(**ids,graph=d),separators=(',',':'))+'\n');cases+=1;total+=d['exact_rendering_count']
                        if cases%2048==0:dump(R/'checkpoint.json',dict(cases=cases,seconds=time.perf_counter()-start));assert time.perf_counter()-start<reg['seconds_cap']
controls=[]
for kind,masks,caps in [('route',reg['route_control_masks'],reg['route_caps']),('state',reg['state_control_masks'],reg['state_caps'])]:
    for mask in masks:
        for cap in caps:
            d=decode([(i%4,i//4) for i in range(8) if mask&(1<<i)],{'a':shapes[0],'b':shapes[0]},[-1,0,1],1,cap if kind=='route' else reg['route_cap'],cap if kind=='state' else reg['state_cap']);controls.append(dict(kind=kind,mask=mask,cap=cap,result=compact(d),graph=d))
dump(R/'cap_controls.json',controls);huge=decode([(i,0) for i in range(100)],{'a':[(0,0)],'b':[(0,0)]},[0],0,3);dump(R/'huge_alias_fixture.json',huge);counter=decode([(0,0),(1,1)],{'b':[(0,0),(1,0)]},[0],2);dump(R/'missing_key_counterexample.json',dict(known_source_label='a',observed_points=[[0,0],[1,1]],remaining_key={'b':[[0,0],[1,0]]},graph=counter,wrong_unique_supported=counter['supported_sequence']==['b']));assert cases==147456;dump(R/'summary.json',dict(cases=cases,all_renderings=total,seconds=time.perf_counter()-start));dump(R/'predictions.json',dict(Q1='PENDING_INDEPENDENT',Q2='PENDING_INDEPENDENT',Q3='PENDING_INDEPENDENT',Q4='PASS'));assert time.perf_counter()-start<reg['seconds_cap'] and sum(p.stat().st_size for p in R.rglob('*') if p.is_file())<reg['artifact_bytes_cap'];print(dict(cases=cases,all_renderings=total,seconds=time.perf_counter()-start))
