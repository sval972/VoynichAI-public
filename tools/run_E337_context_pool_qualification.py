from pathlib import Path
from fractions import Fraction as F
import sys,time,platform,unittest
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,savegz
from tools.E269_control_spec import encode
from tools.E337_context_pool_spec import *
from tools.E282_process_memory import memory
from src.statistics.causal_token_edit_probability import CausalTokenEditModel,EndingContextModel
from src.statistics.causal_token_context_pool import CausalContextPoolPredictor
T=time.perf_counter();reg=load('data/metadata/E337_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert platform.python_version()==reg['python'];R=Path('results/E337/v1');assert not R.exists();R.mkdir(parents=True)
test=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromName('tests.test_E337_causal_token_context_pool'));assert test.wasSuccessful() and test.testsRun==14
dump(R/'fixtures.json',dict(tests=14,failures=0,errors=0,pass_=True));cases=identities=matched=fallback=0
for ci,case in enumerate(CASES):
 edit=CausalTokenEditModel(ALPHABET,ACTION_ALPHA,EMISSION_ALPHA).fit(case['pairs']);ending=EndingContextModel(ALPHABET,STRENGTH).fit(case['pairs'])
 for pi,(name,words) in enumerate((('SOURCE',tuple(p for p,t in case['pairs'])),('WEIGHTED',WEIGHTED_POOL))):
  model=CausalContextPoolPredictor(ending,edit,words,MIX_WEIGHT)
  dump(R/f'pool_{ci}_{pi}.json',encode(dict(fit=case['name'],pool=name,training_words=words,word_frequencies=dict(sorted(model.frequencies.items())),weight=model.weight)))
  records=[];mass=[]
  for previous in PREVIOUS:
   support=model.support(previous);matched+=int(support['matched']);fallback+=int(not support['matched']);local=[]
   for target in WORDS:
    w=model.probabilities(previous,target);p=model.probabilities(previous,target,True);assert w['support']==p['support']==support
    row=dict(previous=previous,target=target,support=support,word={k:w[k] for k in ('ENDING','LOCAL','POOL')},prefix={k:p[k] for k in ('ENDING','LOCAL','POOL')},actual_edit_word=w['actual_edit'],pooled_edit_word=w['pooled_edit'],actual_edit_prefix=p['actual_edit'],pooled_edit_prefix=p['pooled_edit'])
    assert all(v>0 for v in row['word'].values());records.append(row);local.append(row);cases+=1
   for density in ('ENDING','LOCAL','POOL'):
    complete=sum((r['word'][density] for r in local if len(r['target'])<4),F());survival=sum((r['prefix'][density] for r in local if len(r['target'])==4),F());assert complete+survival==1
    mass.append(dict(previous=previous,density=density,complete_through3=complete,surviving4=survival,total=complete+survival));identities+=1
  savegz(R/f'probabilities_{ci}_{pi}.jsonl.gz',encode(records));savegz(R/f'mass_identities_{ci}_{pi}.jsonl.gz',encode(mass))
  dump(R/'progress.json',dict(fit=ci,pool=pi,cases=cases,mass_identities=identities,seconds=time.perf_counter()-T));assert time.perf_counter()-T<=300
elapsed=time.perf_counter()-T;mem=memory();assert (cases,identities)==(2790,270)
dump(R/'producer_summary.json',dict(status='complete_ungraded',cases=cases,word_probabilities=8370,prefix_probabilities=8370,mass_identities=identities,supported_contexts=matched,fallback_contexts=fallback,scientific_fixtures=14,seconds=elapsed,memory=mem,operational=elapsed<=300 and mem['peak_working_set_bytes']<2**30,no_native_counts_or_copying_identification=True,registration_sha256=sha('data/metadata/E337_preregistration.json')))
print('E337: 2,790 context-pool cases saved')
