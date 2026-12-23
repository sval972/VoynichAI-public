from pathlib import Path
from fractions import Fraction as F
import sys,time,platform,unittest
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from tools.E327_control_spec import OBS,SIZES,N,THRESHOLD
from tools.E269_control_spec import encode
from tools.E282_process_memory import memory
from src.statistics.grouped_exact_sequence_probability import GroupedExactProfiles,fraction_receipt
from src.statistics.composite_profile_refusal import dirichlet_sequence_probability
T=time.perf_counter();reg=load('data/metadata/E333_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert platform.python_version()==reg['python'];R=Path('results/E333/v1');assert not R.exists();R.mkdir(parents=True)
suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(n) for n in ('tests.test_E331_structured_sequence_refusal','tests.test_E332_grouped_exact_sequence_probability'));test=unittest.TextTestRunner().run(suite);assert test.wasSuccessful() and test.testsRun==36;dump(R/'fixtures.json',dict(tests=36,failures=0,errors=0,pass_=True))
null=GroupedExactProfiles([tuple(F(*p) for p in r['conditional']) for r in readgz('results/E324/v1/candidate_profiles.jsonl.gz')],(24,)*48);alt=GroupedExactProfiles([tuple(F(*p) for p in r['conditional']) for r in readgz('results/E331/v1/alternative_profiles.jsonl.gz')],(24,)*432)
for wi,world in enumerate(load('results/E327/v1/blind_outputs.json')):
 assert len(world['outputs'])==N;indices=tuple(OBS.index(y) for y in world['outputs']);old=readgz(f'results/E327/v1/decisions_{wi:03d}.jsonl.gz');assert len(old)==5;records=[];ever=dict(GENERAL=False,STRUCTURED=False,HYBRID=False)
 for n,previous in zip(SIZES,old):
  assert previous['world']==world['world'] and previous['n']==n;obs=indices[:n];best=null.evaluate(obs)['maximum_profile_probability'];general=dirichlet_sequence_probability(obs,len(OBS));structured=alt.evaluate(obs)['sequence_probability'];numerators=dict(GENERAL=general,STRUCTURED=structured,HYBRID=(general+structured)/2);out={}
  assert best==F(*previous['refusal']['best_family_likelihood']) and general==F(*previous['refusal']['alternative_probability']) and THRESHOLD==F(*previous['refusal']['threshold'])
  for name,q in numerators.items():
   support=best>0;e=q/best if support else None;refused=not support or e>=THRESHOLD;ever[name]=ever[name] or refused
   out[name]=dict(supported=support,numerator=fraction_receipt(q),best_null=fraction_receipt(best),e_value=fraction_receipt(e) if e is not None else None,refuse=refused,any_checkpoint_refused=ever[name])
  assert out['GENERAL']['refuse']==previous['refusal']['refuse'] and out['GENERAL']['any_checkpoint_refused']==previous['any_checkpoint_refused'];records.append(dict(world=world['world'],n=n,class_confident_diagnostic=previous['class_confident_diagnostic'],numerators=out))
 savegz(R/f'decisions_{wi:03d}.jsonl.gz',records);dump(R/'progress.json',dict(worlds_complete=wi+1,checkpoints=5*(wi+1),numerator_records=15*(wi+1),seconds=time.perf_counter()-T));assert time.perf_counter()-T<=900
elapsed=time.perf_counter()-T;mem=memory();dump(R/'producer_summary.json',dict(status='complete_ungraded',worlds=192,draws=98304,checkpoints=960,numerator_records=2880,scientific_fixtures=36,answers_not_read_by_new_producer=True,adaptive_exposed_not_fresh=True,original_general_records_unchanged=True,seconds=elapsed,memory=mem,operational=elapsed<=900 and mem['peak_working_set_bytes']<2**30,registration_sha256=sha('data/metadata/E333_preregistration.json')));print('2,880 exact numerator diagnostics on exposed E327 streams frozen')
