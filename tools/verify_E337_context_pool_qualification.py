from pathlib import Path
from fractions import Fraction as F
from collections import Counter
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.E269_control_spec import encode
from tools.E337_context_pool_spec import *
from tools.research_checkpoint_helpers import check_guard
T=time.perf_counter();R=Path('results/E337/v1');reg=load('data/metadata/E337_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
check_guard('E337_context_pool_qualification_v1');assert load(R/'fixtures.json')==dict(tests=14,failures=0,errors=0,pass_=True)
cases=identities=matched=fallback=0
for ci,case in enumerate(CASES):
 kernels={(r['previous'],r['target']):r for r in readgz(Path(f'results/E336/v1/probabilities_{ci}.jsonl.gz'))}
 for pi,(name,words) in enumerate((('SOURCE',tuple(p for p,t in case['pairs'])),('WEIGHTED',WEIGHTED_POOL))):
  freq=Counter(words);assert load(R/f'pool_{ci}_{pi}.json')==encode(dict(fit=case['name'],pool=name,training_words=words,word_frequencies=dict(sorted(freq.items())),weight=MIX_WEIGHT))
  records=[];mass=[]
  for previous in PREVIOUS:
   relevant={word:n for word,n in sorted(freq.items()) if len(word)==len(previous) and (word[-1] if word else '$')==(previous[-1] if previous else '$')};N=sum(relevant.values())
   support=dict(previous_length=len(previous),previous_ending=previous[-1] if previous else '$',matched=bool(N),branch='MATCHED' if N else 'BOTH_ENDING_FALLBACK',pool_occurrences=N,pool_distinct_words=len(relevant),previous_in_training_pool=previous in freq,word_frequencies=relevant)
   matched+=int(bool(N));fallback+=int(not N);local=[]
   if N:assert sum((F(n,N) for n in relevant.values()),F())==1
   for target in WORDS:
    row=dict(previous=previous,target=target,support=support)
    for mode in ('word','prefix'):
     base=F(*kernels[previous,target][mode]['ENDING'])
     actual=F(*kernels[previous,target][mode]['EDIT']) if N else None
     pooled=sum((F(n,N)*F(*kernels[word,target][mode]['EDIT']) for word,n in relevant.items()),F()) if N else None
     localprob=(1-MIX_WEIGHT)*base+MIX_WEIGHT*actual if N else base;poolprob=(1-MIX_WEIGHT)*base+MIX_WEIGHT*pooled if N else base
     row[mode]=dict(ENDING=base,LOCAL=localprob,POOL=poolprob);row[f'actual_edit_{mode}']=actual;row[f'pooled_edit_{mode}']=pooled
     if not N:assert localprob==poolprob==base
    records.append(row);local.append(row);cases+=1
   for density in ('ENDING','LOCAL','POOL'):
    complete=sum((r['word'][density] for r in local if len(r['target'])<4),F());survival=sum((r['prefix'][density] for r in local if len(r['target'])==4),F());assert complete+survival==1
    mass.append(dict(previous=previous,density=density,complete_through3=complete,surviving4=survival,total=complete+survival));identities+=1
  assert readgz(R/f'probabilities_{ci}_{pi}.jsonl.gz')==encode(records)
  assert readgz(R/f'mass_identities_{ci}_{pi}.jsonl.gz')==encode(mass)
  dump(R/'audit_progress.json',dict(fit=ci,pool=pi,cases=cases,mass_identities=identities,seconds=time.perf_counter()-T));assert time.perf_counter()-T<=300
assert (cases,identities)==(2790,270);s=load(R/'producer_summary.json');assert (s['supported_contexts'],s['fallback_contexts'])==(matched,fallback)
numeric=time.perf_counter()-T;pred=dict(all2790_supports_frequencies_8370_word_probabilities_exact=True,all8370_prefixes_270_mass_identities_shared_fallback_exact=True,all14_fixtures_retention_endpoints_pass=True,operational_producer300_independent300_peak1GiB=s['operational'] and numeric<=300)
prior=prior_checks();dump(R/'validation.json',dict(status='pass',predictions=pred,joint_qualification_pass=all(pred.values()),cases=cases,word_probabilities=8370,prefix_probabilities=8370,mass_identities=identities,supported_contexts=matched,fallback_contexts=fallback,scientific_fixtures=14,independent_saved_E336_kernels_no_pool_edit_ending_import=True,numerical_seconds=numeric,prior_unique_hash_checks=len(prior),total_seconds=time.perf_counter()-T))
print(dict(status='pass',cases=cases,supported_contexts=matched,fallback_contexts=fallback))
