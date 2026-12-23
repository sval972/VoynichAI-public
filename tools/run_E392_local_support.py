from pathlib import Path
import sys,time,gzip,json,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E392_local_support import reachability,score_extrema
reg=load('data/metadata/E392_preregistration.json');verify_bindings(reg['bindings']);start=time.perf_counter()
res=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromName('tests.test_E392_local_support'));assert res.wasSuccessful() and res.testsRun==8
R=Path('results/E392/v1');assert not R.exists();R.mkdir(parents=True);dump(R/'fixtures.json',dict(tests=8,failures=0,errors=0));summ=[]
for t in reg['thresholds']:
    old=load(f'results/E391/v1/interval_graph_t{t}.json')['read'];assert old['graph']['status']=='COMPLETE'
    with gzip.open(f'results/E391/v1/all_patterns_t{t}.jsonl.gz','rt',encoding='utf8') as f:pats=[json.loads(s) for s in f]
    labels=list(pats[0]['scores']);diag=reachability(old['size'][0],old['graph']['ordered_edges'],reg['target']);ext=score_extrema(pats,old['intervals'],labels,reg['target']);edges=[e for e in old['graph']['ordered_edges'] if e[2] is not None]
    dump(R/f'diagnosis_t{t}.json',dict(threshold=t,size=old['size'],accepted_letter_edges=edges,reachability=diag,per_identity=ext,not_a_decoder_or_isolated_cause=True))
    summ.append(dict(threshold=t,accepted_letter_edges=len(edges),required_identity_interval_counts={k:ext[k]['accepted_interval_count'] for k in reg['target']},greatest_reachable_column=diag['greatest_reachable_column'],width=old['size'][0],complete_target_state_reachable=diag['complete_target_state_reachable']))
    dump(R/'checkpoint.json',dict(thresholds=len(summ),seconds=time.perf_counter()-start));assert time.perf_counter()-start<reg['seconds_cap']
pred=dict(D1='PENDING_INDEPENDENT',D2='PASS' if all(sum(v>0 for v in s['required_identity_interval_counts'].values())<4 for s in summ) else 'FAIL',D3='PASS' if not any(s['complete_target_state_reachable'] for s in summ) else 'FAIL');dump(R/'summary.json',dict(thresholds=summ,seconds=time.perf_counter()-start));dump(R/'predictions.json',pred);assert sum(p.stat().st_size for p in R.rglob('*') if p.is_file())<reg['artifact_bytes_cap'];print(dict(predictions=pred,thresholds=summ))
