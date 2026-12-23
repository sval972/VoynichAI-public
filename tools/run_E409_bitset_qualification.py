from pathlib import Path
import sys,time,gzip,json,unittest,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E409_bounded_bitset_blocks import solve
reg=load('data/metadata/E409_preregistration.json');verify_bindings(reg['bindings']);start=time.perf_counter();t=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromName('tests.test_E409_bounded_bitset_blocks'));assert t.wasSuccessful() and t.testsRun==7;R=Path('results/E409/v1');assert not R.exists();R.mkdir(parents=True);dump(R/'fixtures.json',dict(tests=7,errors=0,failures=0));cases=[]
with gzip.open('results/E406/v1/all_cases.jsonl.gz','rt',encoding='utf8') as f:
    for line in f:cases.append(json.loads(line))
accounting=[]
for z in cases:
    res=solve(z['queries'],z['words'],z['maximum']);assert res['result']==z['result'];accounting.append(dict(case=z['case'],resource_accounting=res['resource_accounting']))
    if len(accounting)%500==0:dump(R/'producer_checkpoint.json',dict(completed=len(accounting),seconds=time.perf_counter()-start))
    assert time.perf_counter()-start<180
savegz(R/'complete_case_resource_records.jsonl.gz',accounting);assert len(accounting)==17199;caps=[]
for case in cases[:16]+cases[-16:]:
    for name,kwargs in [('root',dict(root_visit_cap=1)),('work',dict(compatibility_cap=1)),('node',dict(node_cap=1)),('solution',dict(solution_cap=1)),('time',dict(seconds_cap=1e-12))]:
        r=solve(case['queries'],case['words'],case['maximum'],**kwargs);got=r['result'];completekeys={tuple(tuple(p) for p in s['key']) for s in case['result']['solutions']};found={tuple(tuple(p) for p in s['key']) for s in got['solutions']};assert found<=completekeys
        if got['status']=='CENSORED':assert not got['unique_only_if_complete'] and not got['no_match_only_if_complete']
        if name=='root':assert r['resource_accounting']['root_visits']<=1
        if name=='work':assert r['resource_accounting']['compatibility_intersections']<=1
        caps.append(dict(case=case['case'],budget=name,kwargs=kwargs,output=r))
savegz(R/'all_cap_controls.jsonl.gz',caps);censored=collections.Counter(z['budget'] for z in caps if z['output']['result']['status']=='CENSORED');assert len(caps)==160 and all(censored[name]>0 for name in ['root','work','node','solution','time']);assert sum(p.stat().st_size for p in R.rglob('*') if p.is_file())<reg['artifact_cap_bytes']
dump(R/'producer_summary.json',dict(status='complete_pending_independent_audit',exact_full_output_equivalences=17199,cap_controls=160,censored_by_budget=dict(censored),fixtures=7,predictions={k:'PASS' for k in ['B1','B2','B3','B4','B5']},no_native_or_comparative_values=True,seconds=time.perf_counter()-start));print(load(R/'producer_summary.json'))
