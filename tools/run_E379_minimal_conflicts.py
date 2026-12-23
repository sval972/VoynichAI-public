from pathlib import Path
import sys,time,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E376_joint_lexical_constraints import solve
from tools.E379_conflict_sets import certificates
reg=load('data/metadata/E379_preregistration.json');verify_bindings(reg['bindings']);start=time.perf_counter()
suite=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromName(n) for n in ('tests.test_E376_joint_lexical_constraints','tests.test_E378_audit_relations','tests.test_E379_conflict_sets')])
t=unittest.TextTestRunner().run(suite);assert t.wasSuccessful() and t.testsRun==25
R=Path('results/E379/v1');assert not R.exists();R.mkdir(parents=True);dump(R/'fixtures.json',dict(tests=25,errors=0,failures=0))
voc=load('results/E377/v1/fitting_vocabularies.json');progress=[];summ={}
for view in reg['views']:
    rows=[]
    for mask in reg['all_nonempty_masks']:
        query=[q for i,q in enumerate(reg['queries']) if mask>>i&1]
        result=solve(query,[e['word'] for e in voc[view]],reg['solution_cap'],reg['node_cap'])
        decoded=[[''.join(dict(k)[c] for c in q) for q in query] for k in result['partial_keys']]
        rid=view+'_mask_'+str(mask);dump(R/(rid+'.json'),dict(run_id=rid,view=view,mask=mask,result=result,literal_outputs=decoded))
        r=dict(mask=mask,status=result['status'],count=result['solution_count_found']);rows.append(r);progress.append(dict(run_id=rid,**r))
        dump(R/'producer_checkpoint.json',dict(completed=len(progress),last=rid,seconds=time.perf_counter()-start))
        assert time.perf_counter()-start<reg['math_seconds_cap']
    summ[view]=dict(records=rows,certificates=certificates(rows,63))
dump(R/'summary.json',summ);dump(R/'progress.json',progress)
assert sum(p.stat().st_size for p in R.rglob('*') if p.is_file())<reg['artifact_cap_bytes']
print(dict(cases=len(progress),seconds=time.perf_counter()-start,certificates={v:r['certificates'] for v,r in summ.items()}))
