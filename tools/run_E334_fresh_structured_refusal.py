from pathlib import Path
from fractions import Fraction as F
import sys,time,platform,unittest
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from tools.E334_fresh_control_spec import OBS,SIZES,N,THRESHOLD,CONFIDENCE
from tools.E282_process_memory import memory
from src.statistics.grouped_exact_sequence_probability import GroupedExactProfiles,fraction_receipt
from src.statistics.uniform_alias_class_diagnostic import uniform_alias_class_diagnostic
from src.statistics.composite_profile_refusal import dirichlet_sequence_probability
from tools.research_checkpoint_helpers import check_guard
T=time.perf_counter();reg=load('data/metadata/E334_preregistration.json');R=Path('results/E334/v1')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert platform.python_version()==reg['python'];check_guard('E334_fresh_refusal_worlds_v1');generator=load(R/'generator_binding.json')
for p,h in generator['hashes'].items():assert sha(R/p)==h,p
suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(n) for n in ('tests.test_E331_structured_sequence_refusal','tests.test_E332_grouped_exact_sequence_probability','tests.test_E334_uniform_alias_class_diagnostic'));test=unittest.TextTestRunner().run(suite);assert test.wasSuccessful() and test.testsRun==44;dump(R/'fixtures.json',dict(tests=44,failures=0,errors=0,pass_=True))
if not generator['support_ready']:
 dump(R/'producer_summary.json',dict(status='support_fail',worlds=0,checkpoints=0,scientific_fixtures=44,answers_not_read=True,no_inference=True,seconds=time.perf_counter()-T));print('E334 generator support FAIL; inference not run');sys.exit(0)
null=GroupedExactProfiles([tuple(F(*p) for p in r['conditional']) for r in readgz('results/E324/v1/candidate_profiles.jsonl.gz')],(24,)*48);alt=GroupedExactProfiles([tuple(F(*p) for p in r['conditional']) for r in readgz('results/E331/v1/alternative_profiles.jsonl.gz')],(24,)*432)
for wi,world in enumerate(load(R/'blind_outputs.json')):
 assert len(world['outputs'])==N;indices=tuple(OBS.index(y) for y in world['outputs']);records=[];ever=dict(GENERAL=False,STRUCTURED=False,HYBRID=False)
 for n in SIZES:
  obs=indices[:n];diagnostic=uniform_alias_class_diagnostic(null,obs,24,CONFIDENCE);best=diagnostic['maximum_profile_probability'];general=dirichlet_sequence_probability(obs,len(OBS));structured=alt.evaluate(obs)['sequence_probability'];numerators=dict(GENERAL=general,STRUCTURED=structured,HYBRID=(general+structured)/2);out={}
  assert diagnostic['supported'] and diagnostic['single_description_posterior_max']<=F(1,24)
  for name,q in numerators.items():e=q/best;refused=e>=THRESHOLD;ever[name]=ever[name] or refused;out[name]=dict(supported=True,numerator=fraction_receipt(q),best_null=fraction_receipt(best),e_value=fraction_receipt(e),refuse=refused,any_checkpoint_refused=ever[name])
  records.append(dict(world=world['world'],n=n,class_posterior_max=fraction_receipt(diagnostic['class_posterior_max']),single_description_posterior_max=fraction_receipt(diagnostic['single_description_posterior_max']),ties=list(diagnostic['ties']),class_confident_diagnostic=diagnostic['class_confident'],numerators=out))
 savegz(R/f'decisions_{wi:03d}.jsonl.gz',records);dump(R/'progress.json',dict(worlds_complete=wi+1,checkpoints=5*(wi+1),numerator_records=15*(wi+1),seconds=time.perf_counter()-T));assert time.perf_counter()-T<=900
elapsed=time.perf_counter()-T;mem=memory();dump(R/'producer_summary.json',dict(status='complete_ungraded',worlds=240,draws=122880,checkpoints=1200,numerator_records=3600,scientific_fixtures=44,answers_not_read=True,no_refitting=True,seconds=elapsed,memory=mem,operational=elapsed<=900 and mem['peak_working_set_bytes']<2**30,registration_sha256=sha('data/metadata/E334_preregistration.json'),blind_sha256=sha(R/'blind_outputs.json')));print('3,600 exact fresh numerator records and relative-confidence diagnostics frozen')
