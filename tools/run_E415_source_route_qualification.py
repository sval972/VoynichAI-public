from pathlib import Path
import sys,time,itertools,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E415_source_route_lexical import solve_routes
reg=load('data/metadata/E415_preregistration.json');verify_bindings(reg['bindings']);start=time.perf_counter();R=Path('results/E415/v1');assert not R.exists();R.mkdir(parents=True);t=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromName('tests.test_E415_source_route_lexical'));assert t.wasSuccessful() and t.testsRun==9;dump(R/'fixtures.json',dict(tests=9,errors=0,failures=0));rules=[dict(code='ID'+str(i),spelling=w,source_line=i+1) for i,w in enumerate(['0','1','00','01','10','11'])];queries=[''.join(z) for n in range(1,4) for z in itertools.product('01',repeat=n)];universe=['A','B','AA','AB','BA','BB'];cases=[]
for mask in range(1,64):
    words=[w for i,w in enumerate(universe) if mask>>i&1]
    for pair in itertools.combinations(range(14),2):
        output=solve_routes([queries[i] for i in pair],rules,words);assert output['status']=='COMPLETE';cases.append(dict(case_id=len(cases),mask=mask,pair=list(pair),words=words,rules=rules,output=output))
    assert time.perf_counter()-start<300
assert len(cases)==5733;savegz(R/'finite_cases.jsonl.gz',cases);caps=[]
for family in ['combination_cap','solution_cap','node_cap']:
    for cap in range(1,6):caps.append(dict(family=family,cap=cap,rules=rules,words=universe,output=solve_routes(['000','001'],rules,universe,**{family:cap})))
dump(R/'cap_controls.json',caps);collision=solve_routes(['000'],[dict(code='U0',spelling='0',source_line=1),dict(code='U1',spelling='00',source_line=2)],['AB','BA']);dump(R/'same_key_route_output_control.json',collision);assert sum(p.stat().st_size for p in R.rglob('*') if p.is_file())<=268435456;dump(R/'producer_summary.json',dict(status='complete_pending_independent_audit',finite_cases=5733,cap_controls=15,fixtures=9,predictions=dict(A1='PENDING_AUDIT',A2='PASS',A3='PENDING_AUDIT',A4='PENDING_AUDIT',A5='PASS'),no_native_comparative_or_protected_values=True,seconds=time.perf_counter()-start,artifact_bytes=sum(p.stat().st_size for p in R.rglob('*') if p.is_file())));print(load(R/'producer_summary.json'))
