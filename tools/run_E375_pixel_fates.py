from pathlib import Path
import sys,time,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E375_pixel_fates import compare
reg=load('data/metadata/E375_preregistration.json');verify_bindings(reg['bindings']);start=time.perf_counter()
suite=unittest.defaultTestLoader.loadTestsFromName('tests.test_E375_pixel_fates');res=unittest.TextTestRunner().run(suite);assert res.wasSuccessful() and res.testsRun==10
R=Path('results/E375/v1');assert not R.exists();R.mkdir(parents=True);dump(R/'fixtures.json',dict(tests=10,failures=0,errors=0))
ref=load('results/E358/v1/ownership_t130_c8.json');scores=load('results/E374/v1/all_score_records.json');records=[]
for t in (100,160):
    query=load(f'results/E358/v1/ownership_t{t}_c8.json')
    for i,c in enumerate(reg['cells']):
        label=c['id'][4:];sc=[r for r in scores if r['stage']=='threshold_transfer' and r['grid']==32 and r['threshold']==t and r['true_supplied_identity']==label];assert len(sc)==1
        records.append(dict(label=label,threshold=t,owner=i,comparison=compare(ref,query,i),original_E374_primary_decision=sc[0]['decision'],original_E374_forced_unique_correct=sc[0]['forced_unique_correct']))
    dump(R/f'checkpoint_t{t}.json',dict(threshold=t,records=len(records),seconds=time.perf_counter()-start));assert time.perf_counter()-start<reg['math_seconds_cap']
dump(R/'all_pixel_fate_records.json',records)
sel=[r for r in records if r['threshold']==100 and r['label'] in reg['conditional_extent_prediction_labels']];assert len(sel)==2
pred=dict(D1='PENDING_INDEPENDENT',D2='PASS' if all(r['comparison']['extent_shift_at_least_one_fifth'] for r in sel) else 'FAIL');dump(R/'predictions.json',pred)
summary=[dict(label=r['label'],threshold=r['threshold'],dimensions=[r['comparison']['reference_dimensions'],r['comparison']['query_dimensions']],area=[r['comparison']['reference_area'],r['comparison']['query_area']],fates=r['comparison']['fate_counts'],query_only=len(r['comparison']['query_only_pixels']),extent_change=r['comparison']['absolute_relative_dimension_changes'],extent_one_fifth=r['comparison']['extent_shift_at_least_one_fifth'],original_refused=r['original_E374_primary_decision']['refused']) for r in records];dump(R/'summary.json',summary);print(dict(predictions=pred,selected=[r for r in summary if r['threshold']==100 and r['label'] in reg['already_observed_refusals']],seconds=time.perf_counter()-start))
