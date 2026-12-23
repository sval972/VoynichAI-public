from pathlib import Path
import sys,time,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.E359_horizontal_candidates import candidates
from tests.test_E359_horizontal_candidates import Projection
from tools.research_checkpoint_helpers import check_guard
start=time.perf_counter();reg=load('data/metadata/E359_preregistration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
check_guard('E357_components_qualification_v1');check_guard('E358_window_ownership_independent_v1')
suite=unittest.defaultTestLoader.loadTestsFromTestCase(Projection);r=unittest.TextTestRunner().run(suite);assert r.wasSuccessful() and r.testsRun==8
R=Path('results/E359/v1');assert not R.exists();R.mkdir(parents=True);dump(R/'fixtures.json',dict(tests=r.testsRun,failures=0,errors=0));summ=[]
for desc in reg['records']:
    src=load(desc['source']);printed=desc['role']=='printed_key';cs=[v['component'] for v in src['all_global_components']] if printed else src['all_components']
    out=candidates(cs,desc['width'],desc['height'],reg['min_area'])
    if printed:
        for u in out['units']:
            owners=sorted({src['all_global_components'][i]['owner'] for i in u['component_indices'] if src['all_global_components'][i]['owner'] is not None})
            unknown=any(src['all_global_components'][i]['owner'] is None for i in u['component_indices'])
            u['component_owner_indices']=owners;u['has_unknown_owner']=unknown;u['specific_owner']=owners[0] if len(owners)==1 and not unknown else None
            u['cell_membership_counts']=[sum(src['all_global_components'][i]['counts'][j] for i in u['component_indices']) for j in range(23)]
    out['descriptor']=desc;out['source_sha256']=sha(desc['source']);out['matches_expanded_reference']=None if desc['reference_length'] is None else out['candidate_count']==desc['reference_length']
    dump(R/f'{desc["id"]}_t{desc["threshold"]}_c{desc["connectivity"]}.json',out)
    summ.append(dict(descriptor=desc,candidate_count=out['candidate_count'],retained_component_count=out['retained_component_count'],small_component_count=out['small_component_count'],matches_expanded_reference=out['matches_expanded_reference'],specific_owner_sequence=[u['specific_owner'] for u in out['units']] if printed else None))
    assert time.perf_counter()-start<=reg['math_seconds_cap']
    if desc['id']=='ink_blank':dump(R/f'checkpoint_t{desc["threshold"]}_c{desc["connectivity"]}.json',dict(records=len(summ),seconds=time.perf_counter()-start))
primary=[s for s in summ if s['descriptor']['connectivity']==8];key=[s for s in primary if s['descriptor']['role']=='printed_key']
robust=[f'ink_{i}' for i in range(1,7) if [s['matches_expanded_reference'] for s in primary if s['descriptor']['id']==f'ink_{i}']==[False]*3]
g3=all(s['candidate_count']==23 and s['specific_owner_sequence']==list(range(23)) for s in key)
g5=all(s['candidate_count']==7 for s in primary if s['descriptor']['id']=='ink_1')
dump(R/'summary.json',summ);pred=dict(G1='PASS',G2='PENDING_INDEPENDENT',G3='PASS' if g3 else 'FAIL',G4='PASS' if robust else 'FAIL',G5='PASS' if g5 else 'FAIL',robust_ink_mismatches=robust,no_letter_partition_certified=True,seconds=time.perf_counter()-start);dump(R/'predictions.json',pred);print(pred)
