from pathlib import Path
import sys,time,json,gzip,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E376_joint_lexical_constraints import solve
reg=load('data/metadata/E376_preregistration.json');verify_bindings(reg['bindings']);start=time.perf_counter()
suite=unittest.defaultTestLoader.loadTestsFromName('tests.test_E376_joint_lexical_constraints');res=unittest.TextTestRunner().run(suite);assert res.wasSuccessful() and res.testsRun==14
R=Path('results/E376/v1');assert not R.exists();R.mkdir(parents=True);dump(R/'fixtures.json',dict(tests=14,failures=0,errors=0))
count=0;solutions=0;zero=0;max_nodes=0
with gzip.open(R/'all_finite_cases.jsonl.gz','wt',encoding='utf-8',newline='\n') as f:
    for subset in range(4096):
        dictionary=[w for i,w in enumerate(reg['dictionary_universe']) if subset>>i&1]
        for family,queries in enumerate(reg['query_families']):
            r=solve(queries,dictionary,reg['solution_cap'],reg['node_cap']);assert r['status']=='COMPLETE';record=dict(dictionary_subset=subset,query_family=family,result=r);f.write(json.dumps(record,separators=(',',':'),ensure_ascii=False)+'\n');count+=1;solutions+=r['solution_count_found'];zero+=r['solution_count_found']==0;max_nodes=max(max_nodes,r['nodes'])
        if (subset+1)%256==0:dump(R/f'checkpoint_subset_{subset+1:04d}.json',dict(dictionary_subsets_done=subset+1,cases=count,seconds=time.perf_counter()-start));assert time.perf_counter()-start<reg['math_seconds_cap']
caps=[dict(queries=['a','b'],dictionary=['x','y','z'],solution_cap=1,node_cap=1000),dict(queries=['a','b'],dictionary=['x','y','z'],solution_cap=100,node_cap=1),dict(queries=['a'],dictionary=['x','y','z'],solution_cap=100,node_cap=2)]
dump(R/'capped_cases.json',[dict(inputs=c,result=solve(c['queries'],c['dictionary'],c['solution_cap'],c['node_cap'])) for c in caps]);dump(R/'summary.json',dict(cases=count,total_partial_key_entries=solutions,no_solution_cases=zero,max_nodes=max_nodes,seconds=time.perf_counter()-start,case_archive_sha256=sha(R/'all_finite_cases.jsonl.gz')));dump(R/'predictions.json',dict(G1='PENDING_INDEPENDENT',G2='PASS',G3='PENDING_INDEPENDENT',G4='PENDING_INDEPENDENT'));assert count==98304 and sum(p.stat().st_size for p in R.rglob('*') if p.is_file())<reg['new_artifact_cap_bytes'];print(load(R/'summary.json'))
