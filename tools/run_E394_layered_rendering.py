from pathlib import Path
import sys,time,json,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E394_layered_rendering import decode
reg=load('data/metadata/E394_preregistration.json');verify_bindings(reg['bindings']);start=time.perf_counter();r=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromName('tests.test_E394_layered_rendering'));assert r.wasSuccessful() and r.testsRun==14
R=Path('results/E394/v1');assert not R.exists();R.mkdir(parents=True);dump(R/'fixtures.json',dict(tests=14,failures=0,errors=0));shapes=[[(i%2,i//2) for i in range(4) if mask&(1<<i)] for mask in range(16) if mask&5 and mask&10 and mask&3];assert len(shapes)==8;cases=0;allroutes=0
def compact(d):
    paths=sorted([[ [d['candidates'][d['edges'][e][2]][k] for k in ['label','start','end']] for e in path] for path in d['retained_routes']])
    return dict(status=d['status'],exact_rendering_count=d['exact_rendering_count'],proven_rendering_count_lower_bound=d['proven_rendering_count_lower_bound'],graph_construction_complete=d['graph_construction_complete'],renderings=paths,retained_sequences=d['retained_sequences'],retained_sequences_exhaustive=d['retained_sequences_exhaustive'],supported_sequence=d['supported_sequence'],refused=d['refused'],reason=d['reason'])
with (R/'all_cases.jsonl').open('w',encoding='utf8',newline='\n') as f:
    for mask in range(256):
        pts=[(i%4,i//4) for i in range(8) if mask&(1<<i)]
        for i,a in enumerate(shapes):
            for j,b in enumerate(shapes):
                for gi,gaps in enumerate(reg['gap_laws']):
                    d=decode(pts,{'a':a,'b':b},gaps,reg['route_cap'],reg['state_cap']);assert d['status']=='COMPLETE';out=compact(d);f.write(json.dumps(dict(mask=mask,key=[i,j],gap_law=gi,result=out),separators=(',',':'))+'\n');cases+=1;allroutes+=d['exact_rendering_count']
                    if cases%2048==0:dump(R/'checkpoint.json',dict(cases=cases,seconds=time.perf_counter()-start));assert time.perf_counter()-start<reg['seconds_cap']
controls=[]
for mask in reg['route_control_masks']:
    for cap in reg['route_caps']:
        d=decode([(i%4,i//4) for i in range(8) if mask&(1<<i)],{'a':shapes[0],'b':shapes[0]},[-1,0,1],cap,reg['state_cap']);controls.append(dict(kind='route',mask=mask,cap=cap,result=compact(d)))
for mask in reg['state_control_masks']:
    for cap in reg['state_caps']:
        d=decode([(i%4,i//4) for i in range(8) if mask&(1<<i)],{'a':shapes[0],'b':shapes[0]},[-1,0,1],10000,cap);controls.append(dict(kind='state',mask=mask,cap=cap,result=compact(d)))
dump(R/'cap_controls.json',controls);huge=decode([(i,0) for i in range(100)],{'a':[(0,0)],'b':[(0,0)]},[0],3);dump(R/'huge_alias_fixture.json',huge);assert cases==reg['cases'];dump(R/'summary.json',dict(cases=cases,all_renderings=allroutes,route_controls=18,state_controls=9,seconds=time.perf_counter()-start));dump(R/'predictions.json',dict(Q1='PENDING_INDEPENDENT',Q2='PASS',Q3='PENDING_INDEPENDENT'));assert time.perf_counter()-start<reg['seconds_cap'] and sum(p.stat().st_size for p in R.rglob('*') if p.is_file())<reg['artifact_bytes_cap'];print(dict(cases=cases,all_renderings=allroutes,seconds=time.perf_counter()-start))
