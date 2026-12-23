from pathlib import Path
from fractions import Fraction as F
from math import log
from datetime import datetime,timezone
import sys,time,platform,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from tools.E269_control_spec import encode
from tools.E307_control_spec import CASES
from tools.E295_forward_reference import evidence
from tools.E301_fixed_word_reference import conditional_probability
from tools.E316_model_ambiguity import exact_join,log_join
from tools.E282_process_memory import memory
T=time.perf_counter();R=Path('results/E316/v1');reg=load('data/metadata/E316_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert not R.exists() and platform.python_version()==reg['python'];R.mkdir(parents=True);dump(R/'execution_binding.json',dict(registration_sha256=sha('data/metadata/E316_preregistration.json'),started_utc=datetime.now(timezone.utc).isoformat()))
f=unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.discover('tests',pattern='test_E316_probability_joins.py'));assert f.wasSuccessful() and f.testsRun==4;dump(R/'fixtures.json',dict(tests=4,failures=len(f.failures),errors=len(f.errors),pass_=True));old=readgz('results/E310/v1/mode_records.jsonl.gz');tiny=[]
for case,r in zip(CASES,old):
 c=case['channel'];ref=evidence(case['observation'],case['word_counts'],F(1,10),c);win=F(*r['analysis']['winning_joint_mass']);a=exact_join(win,ref['evidence']);assert a['supported']==r['analysis']['supported'];tiny.append(dict(index=case['index'],mode=r['analysis']['mode'],winning_mass=win,evidence=ref['evidence'],analysis=a))
savegz(R/'tiny_ambiguity_records.jsonl.gz',encode(tiny));inp=load('data/metadata/E301_study_input.json');cert=readgz('results/E311/v1/historical_certificate.jsonl.gz')[0];rows=[tuple(F(*p) for p in row) for row in cert['rows']];binding={tuple(r['context']):r for r in cert['contexts']};cols={c:i for i,c in enumerate(cert['tokens'])};g=binding[None,None]['group']
def prior(word):
 p=F(1);ctx=(None,None)
 for c in (*word,None):p*=rows[binding[ctx]['row']][cols[c]];ctx=ctx[1],c
 return p
fixed=readgz('results/E311/v1/historical_mode_records.jsonl.gz');evidences={channel:readgz(f'results/{eid}/v1/case_records.jsonl.gz') for channel,eid in (('BACKGROUND_ONLY','E306'),('FROZEN_TOP1_UNIFORM','E309'))};references={channel:readgz(path) for channel,path in (('BACKGROUND_ONLY','results/E306/v1/historical_forward_references.jsonl.gz'),('FROZEN_TOP1_UNIFORM','results/E308/v1/historical_reference_records.jsonl.gz'))};historical=[]
for channel in ('BACKGROUND_ONLY','FROZEN_TOP1_UNIFORM'):
 for i,obs in enumerate(('',inp['queries'][1]['raw'])):
  if channel=='FROZEN_TOP1_UNIFORM':a=fixed[i]['analysis'];mode=a['mode'];mass=F(*a['winning_joint_mass']);candidates=a['candidates']
  else:
   words={''} if not obs else {cert['maxima'][n][g][1] for n in range(1,9)}
   if obs in cert['alphabet']:words.add(obs)
   cs=[]
   for w in sorted(words):
    pi=prior(w);q=conditional_probability(w,obs,inp['units'],8,(),(),F(1,1000))
    if q:cs.append(dict(word=w,source_prior=pi,channel_probability=q,joint_mass=pi*q))
   winner=min(cs,key=lambda r:(-r['joint_mass'],r['word']));mode=winner['word'];mass=winner['joint_mass'];candidates=encode(cs)
  e=evidences[channel][i];assert e['status']=='COMPLETE' and e['observation']==obs;ref=references[channel][i]['reference'] if channel=='BACKGROUND_ONLY' else references[channel][i]['analysis'];z=ref['evidence'];joined=log_join(mass,e['analysis']['log_evidence']);alternate=log_join(mass,log(z));assert abs(joined['maximum_word_posterior_display']-alternate['maximum_word_posterior_display'])<=1e-8;historical.append(dict(channel=channel,observation=obs,mode=mode,winning_mass=mass,candidates=candidates,evidence_log=e['analysis']['log_evidence'],independent_reference_evidence=z,analysis=joined,independent_reference_maxposterior=alternate['maximum_word_posterior_display']))
savegz(R/'historical_ambiguity_records.jsonl.gz',encode(historical));elapsed=time.perf_counter()-T;mem=memory();pred=dict(all64_exact_tiny_joins_and_four_fixtures_valid=True,all_four_historical_source_mode_and_reference_joins_valid=True,both_nonempty_model_maximum_word_posteriors_below_half=all(r['analysis']['maximum_word_posterior_display']<.5 for r in historical if r['observation']),operational_300seconds_512MiB=elapsed<=300 and mem['peak_working_set_bytes']<=512*2**20);dump(R/'summary.json',dict(predictions=pred,joint_diagnostic_pass=all(pred.values()),tiny_cases=64,historical_cases=4,scientific_fixtures=4,nonempty_model_maxposterior_displays=[r['analysis']['maximum_word_posterior_display'] for r in historical if r['observation']],seconds=elapsed,memory=mem,approximate_conditional_model_not_semantic_confidence=True,no_corpus_native_or_truth_accuracy=True));print(load(R/'summary.json'))
