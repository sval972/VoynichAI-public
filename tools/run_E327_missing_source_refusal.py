from pathlib import Path
from fractions import Fraction as F
import sys,time,unittest,platform
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from tools.E269_control_spec import encode
from tools.E327_control_spec import OBS,SIZES,N,THRESHOLD,CONFIDENCE_DIAGNOSTIC
from src.statistics.finite_profile_inference import profile_posterior
from src.statistics.composite_profile_refusal import family_refusal
from tools.research_checkpoint_helpers import check_guard
from tools.E282_process_memory import memory
T=time.perf_counter();reg=load('data/metadata/E327_preregistration.json');R=Path('results/E327/v1')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert platform.python_version()==reg['python'];check_guard('E327_missing_source_worlds_v1')
g=load(R/'generator_binding.json');assert g['registration_sha256']==sha('data/metadata/E327_preregistration.json') and sha(R/'blind_outputs.json')==g['blind_sha256']
suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(n) for n in ('tests.test_E325_finite_profile_inference','tests.test_E326_composite_refusal'));test=unittest.TextTestRunner().run(suite);assert test.wasSuccessful() and test.testsRun==24
dump(R/'fixtures.json',dict(tests=24,failures=0,errors=0,pass_=True));rows=tuple(tuple(F(*p) for p in r['conditional']) for r in readgz('results/E324/v1/candidate_profiles.jsonl.gz'));assert len(rows)==48 and all(min(row)>0 for row in rows)
for wi,b in enumerate(load(R/'blind_outputs.json')):
    assert len(b['outputs'])==N;indices=tuple(OBS.index(y) for y in b['outputs']);records=[];ever=False
    for n in SIZES:
        post=profile_posterior(rows,indices[:n],(24,)*48);refusal=family_refusal(rows,indices[:n],THRESHOLD);ever=ever or refusal['refuse']
        assert post['supported'] and refusal['supported'] and sum(post['class_posterior'],F())==1 and max(post['single_description_posterior'])<=F(1,24)
        records.append(dict(world=b['world'],n=n,class_posterior=post['class_posterior'],single_description_max=max(post['single_description_posterior']),tied_best_profiles=post['ties'],refusal=refusal,any_checkpoint_refused=ever,class_confident_diagnostic=max(post['class_posterior'])>=CONFIDENCE_DIAGNOSTIC))
    savegz(R/f'decisions_{wi:03d}.jsonl.gz',encode(records));dump(R/'progress.json',dict(worlds_complete=wi+1,decisions=5*(wi+1),seconds=time.perf_counter()-T));assert time.perf_counter()-T<=900
elapsed=time.perf_counter()-T;mem=memory();dump(R/'producer_summary.json',dict(status='complete_ungraded',worlds=192,decisions=960,answers_not_read=True,no_refitting=True,blind_sha256=sha(R/'blind_outputs.json'),seconds=elapsed,memory=mem,operational=elapsed<=900 and mem['peak_working_set_bytes']<2**30));print('960 source-blind family decisions frozen')
