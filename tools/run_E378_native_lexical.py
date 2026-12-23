from pathlib import Path
import sys,time,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E376_joint_lexical_constraints import solve
reg=load('data/metadata/E378_preregistration.json');verify_bindings(reg['bindings']);start=time.perf_counter()
suite=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromName(n) for n in ('tests.test_E376_joint_lexical_constraints','tests.test_E378_audit_relations')])
t=unittest.TextTestRunner().run(suite);assert t.wasSuccessful() and t.testsRun==22
rank=load('results/E371/v1/PAIR_candidate_rank.json');assert [r['token'] for r in rank]==reg['queries']
nodes={n['token']:n for n in readgz('results/E371/v1/PAIR_all_surface_nodes.jsonl.gz')}
selected=[dict(rank=r,node=nodes[r['token']]) for r in rank]
R=Path('results/E378/v1');assert not R.exists();R.mkdir(parents=True)
dump(R/'fixtures.json',dict(tests=22,errors=0,failures=0));dump(R/'selected_source_nodes.json',selected)
voc=load('results/E377/v1/fitting_vocabularies.json');progress=[]
for view,count in zip(reg['views'],reg['source_types']):
    words=[e['word'] for e in voc[view]];assert len(words)==len(set(words))==count
    for n in reg['prefixes']:
        query=reg['queries'][:n];res=solve(query,words,reg['solution_cap'],reg['node_cap'])
        decoded=[[''.join(dict(k)[c] for c in q) for q in query] for k in res['partial_keys']]
        rid=view+'_prefix_'+str(n)
        dump(R/(rid+'.json'),dict(run_id=rid,view=view,prefix=n,result=res,literal_outputs=decoded))
        progress.append(dict(run_id=rid,view=view,prefix=n,status=res['status'],solutions_found=res['solution_count_found'],root_counts=res['root_candidate_counts'],seconds=time.perf_counter()-start))
        dump(R/'producer_checkpoint.json',dict(completed=len(progress),last=rid,seconds=time.perf_counter()-start))
        assert time.perf_counter()-start<reg['math_seconds_cap']
dump(R/'summary.json',progress)
assert sum(p.stat().st_size for p in R.rglob('*') if p.is_file())<reg['artifact_cap_bytes']
print(dict(runs=len(progress),summary=progress,seconds=time.perf_counter()-start))
