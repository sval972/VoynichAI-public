from pathlib import Path
import sys,time,hashlib,json,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.E357_ink_components import components,gray_pixel
from tools.E357_independent_run_components import row_run_components,scalar_gray
from tests.test_E357_ink_components import InkComponents
start=time.perf_counter();reg=load('data/metadata/E357_preregistration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
suite=unittest.defaultTestLoader.loadTestsFromTestCase(InkComponents);r=unittest.TextTestRunner().run(suite);assert r.wasSuccessful() and r.testsRun==reg['fixtures']
R=Path('results/E357/qualification_v1');assert not R.exists();R.mkdir(parents=True)
dump(R/'fixtures.json',dict(tests=r.testsRun,failures=len(r.failures),errors=len(r.errors)))
digest=hashlib.sha256();cases=0
for conn in reg['exhaustive_connectivities']:
    for code in range(reg['exhaustive_masks']):
        mask=bytes((code>>i)&1 for i in range(16));a=components(mask,4,4,conn);b=row_run_components(mask,4,4,conn);assert a==b,(conn,code,a,b)
        assert sum(c['area'] for c in a)==sum(mask) and sorted(i for c in a for i in c['pixels'])==[i for i,v in enumerate(mask) if v]
        digest.update(json.dumps([conn,code,a],sort_keys=True,separators=(',',':')).encode());cases+=1
        if (code+1)%16384==0:
            dump(R/f'checkpoint_{conn}_{code+1}.json',dict(cases=cases,connectivity=conn,last_complete_mask=code,rolling_sha256=digest.hexdigest(),seconds=time.perf_counter()-start))
            assert time.perf_counter()-start<=reg['math_seconds_cap']
gray_cases=0
for r in (0,1,100,129,130,131,159,160,161,254,255):
    for g in (0,1,100,129,130,131,159,160,161,254,255):
        for b in (0,1,100,129,130,131,159,160,161,254,255):
            assert gray_pixel((r,g,b))==scalar_gray((r,g,b));gray_cases+=1
seconds=time.perf_counter()-start;assert cases==131072 and seconds<=reg['math_seconds_cap']
dump(R/'validation.json',dict(status='pass',mask_connectivity_cases=cases,masks_per_connectivity=65536,connectivities=[4,8],complete_partition_area_bbox_pixels_matched=True,all_noise_retained=True,gray_scalar_cases=gray_cases,scientific_fixtures=reg['fixtures'],rolling_sha256=digest.hexdigest(),seconds=seconds,no_historical_source_pixels_analyzed=True,registration_sha256=sha('data/metadata/E357_preregistration.json')))
print(dict(status='pass',mask_cases=cases,gray_cases=gray_cases,seconds=seconds))
