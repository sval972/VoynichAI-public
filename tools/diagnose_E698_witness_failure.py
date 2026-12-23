from pathlib import Path
import sys,random
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.exact_char_prior import fit_prior
from src.statistics.soft_boundary_prior import SoftBoundaryPrior
from tools.E698_exhaustive_boundary_oracle import enumerate_renderings,result_from_rows
verify_bindings(load('data/metadata/E698_code_freeze.json')['bindings']);g=load('logs/storage_resume_2026_10_03/E698_SOURCEFREE_SOFT_BOUNDARY_QUALIFICATION_guard.json');assert not g['storage_events'] and g['worker_returncode']==1;rng=random.Random(698)
for ci in range(1024):
    alphabet=list('ABCD'[:rng.randint(2,4)]);training=[' '.join(''.join(rng.choice(alphabet) for _ in range(rng.randint(1,5))) for _ in range(rng.randint(1,5))) for _ in range(rng.randint(0,6))];model=fit_prior(training,2,alphabet+[' ']);text=''.join(rng.choice(alphabet) for _ in range(rng.randint(1,8)));actual=SoftBoundaryPrior(model).exact(text);rows=enumerate_renderings(text,model);expected=result_from_rows(rows);bad=[k for k in expected if actual[k]!=expected[k]]
    if bad:
        out=Path('results/E698/v1/FAILURE_DIAGNOSTIC');out.mkdir(parents=True,exist_ok=False);dump(out/'first_witness_mismatch.json',dict(case=ci,alphabet=alphabet,training_strings=training,model=model,observed_letters=text,producer_v1=actual,independent=expected,mismatched_fields=bad,all_renderings=rows,original_frozen_code_unchanged=True));print(dict(case=ci,text=text,mismatched_fields=bad,actual=actual,expected=expected));break
else:raise AssertionError('Expected preserved mismatch')
