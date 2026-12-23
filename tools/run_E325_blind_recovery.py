from pathlib import Path
from fractions import Fraction as F
import sys,time,unittest,platform
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,savegz
from tools.E269_control_spec import encode
from tools.E325_control_spec import profiles,OBS,SIZES,TRAIN
from src.statistics.finite_profile_inference import profile_posterior
from tools.research_checkpoint_helpers import check_guard
from tools.E282_process_memory import memory
T=time.perf_counter();reg=load('data/metadata/E325_preregistration.json');R=Path('results/E325/v1')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert platform.python_version()==reg['python'];check_guard('E325_blind_worlds_v1')
g=load(R/'generator_binding.json');assert g['registration_sha256']==sha('data/metadata/E325_preregistration.json') and sha(R/'blind_training.json')==g['hashes']['blind_training']
suite=unittest.defaultTestLoader.loadTestsFromName('tests.test_E325_finite_profile_inference');test=unittest.TextTestRunner().run(suite);assert test.wasSuccessful() and test.testsRun==12
dump(R/'fixtures.json',dict(tests=12,failures=0,errors=0,pass_=True));rows=profiles();assert len(rows)==48
for wi,b in enumerate(load(R/'blind_training.json')):
    assert len(b['training'])==TRAIN;records=[]
    for n in SIZES:
        post=profile_posterior(rows,tuple(OBS.index(obs) for obs in b['training'][:n]),(24,)*48)
        assert post['supported'] and max(post['single_description_posterior'])<=F(1,24)
        records.append(dict(world=b['world'],n=n,inference=post))
    savegz(R/f'decisions_{wi:03d}.jsonl.gz',encode(records))
    dump(R/'progress.json',dict(worlds_complete=wi+1,decisions=4*(wi+1),seconds=time.perf_counter()-T));assert time.perf_counter()-T<=300
elapsed=time.perf_counter()-T;mem=memory();dump(R/'producer_summary.json',dict(status='complete_ungraded',worlds=96,decisions=384,answers_not_read=True,heldout_not_read=True,seconds=elapsed,memory=mem,operational=elapsed<=300 and mem['peak_working_set_bytes']<512*2**20,blind_sha256=sha(R/'blind_training.json')));print('384 blind decisions frozen; no answers or heldout read')
