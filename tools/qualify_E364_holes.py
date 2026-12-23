from pathlib import Path
import sys,time,unittest,hashlib,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.E364_digital_holes import holes
from tools.E364_independent_holes import direct_holes
from tests.test_E364_digital_holes import HoleTopology
from tools.research_checkpoint_helpers import check_guard
start=time.perf_counter();reg=load('data/metadata/E364_preregistration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
check_guard('E357_components_qualification_v1');assert load('results/E357/qualification_v1/validation.json')['mask_connectivity_cases']==131072
suite=unittest.defaultTestLoader.loadTestsFromTestCase(HoleTopology);r=unittest.TextTestRunner().run(suite);assert r.wasSuccessful() and r.testsRun==10
R=Path('results/E364/qualification_v1');assert not R.exists();R.mkdir(parents=True);dump(R/'fixtures.json',dict(tests=10,failures=0,errors=0))
rolling=hashlib.sha256();cases=hole_entries=0
for n in range(65536):
    mask=bytes((n>>i)&1 for i in range(16))
    for conn in reg['foreground_connectivities']:
        a=holes(mask,4,4,conn);b=direct_holes(mask,4,4,conn);assert a==b,(n,conn,a,b)
        rolling.update(json.dumps([n,conn,a],separators=(',',':')).encode());cases+=1;hole_entries+=len(a)
        if cases%16384==0:
            dump(R/f'checkpoint_{cases}.json',dict(cases=cases,hole_entries=hole_entries,rolling_sha256=rolling.hexdigest(),seconds=time.perf_counter()-start));assert time.perf_counter()-start<=300
assert cases==reg['expected_cases']
diag=bytes([0,1,1,1,0,1,1,1,1]);contrast=[len(holes(diag,3,3,c)) for c in (8,4)];assert contrast==[1,0]
v=dict(status='pass',registration_sha256=sha('data/metadata/E364_preregistration.json'),scientific_fixtures=10,mask_connectivity_cases=cases,all_hole_partitions_exact=True,hole_entries_compared=hole_entries,rolling_sha256=rolling.hexdigest(),diagonal_escape_hole_counts=contrast,no_real_pixels_or_corpus=True,seconds=time.perf_counter()-start,final_gates=dict(G1='PASS',G2='PASS',G3='PASS'))
dump(R/'validation.json',v);print(v)
