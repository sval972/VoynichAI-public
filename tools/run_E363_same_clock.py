from pathlib import Path
import sys,time,unittest
from datetime import datetime,timezone
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.E363_same_clock_labels import select,next_extra
from tests.test_E363_same_clock_labels import Clock
start=time.perf_counter();reg=load('data/metadata/E363_preregistration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
suite=unittest.defaultTestLoader.loadTestsFromTestCase(Clock);r=unittest.TextTestRunner().run(suite);assert r.wasSuccessful() and r.testsRun==6
R=Path('results/E363/v1');assert not R.exists();R.mkdir(parents=True);dump(R/'fixtures.json',dict(tests=6,failures=0,errors=0))
all_pairs=load('results/E352/v1/paired_label_ledger.json');found=select(all_pairs,reg['page'],reg['clock']);assert any(p['locus_id']==reg['old_target'] for p in found)
original=load('results/E351/v1/selected_page_line_ledger.json');raw=[r for r in original if r['page']==reg['page'] and r['locus_id'] in {p['locus_id'] for p in found} and r['source_id'] in ('ZL','IT')]
assert len(raw)==2*len(found) and all(r['split']=='train' and r['locus_type']=='Lz' for r in raw)
extra=next_extra(found,reg['old_target']);dump(R/'selected_pairs.json',found);dump(R/'selected_raw_witness_records.json',raw)
dump(Path('data/metadata/E363_next_candidate_freeze.json'),dict(frozen_utc=datetime.now(timezone.utc).isoformat(),selected_pair=extra,source_ledger_sha256=sha('results/E352/v1/paired_label_ledger.json'),mechanical_lowest_numeric_eligible=True,no_new_physical_view_or_fit=True))
summary=dict(selected_clock_pairs=len(found),both_plain_equal=sum(p['both_plain'] and p['plain_equal'] for p in found),next_locus=None if extra is None else extra['locus_id'],no_radius_or_coordinate_truth=True,all_uncertainty_retained=True)
pred=dict(P1='PENDING_INDEPENDENT',P2='PASS' if len(found)>=2 else 'FAIL',P3='PASS' if extra is not None else 'FAIL',seconds=time.perf_counter()-start);assert pred['seconds']<=300
dump(R/'summary.json',summary);dump(R/'predictions.json',pred);print(dict(summary=summary,predictions=pred,selected_literals=[(p['locus_id'],p['ZL_literal'],p['IT_literal']) for p in found]))
