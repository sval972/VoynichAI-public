from pathlib import Path
from fractions import Fraction as F
from collections import Counter
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.E344_conditional_MAP_control_spec import POOLS
from tools.E342_conditional_edit_spec import PROFILES,DATASETS,words
from tools.E342_enumeration_reference import enumerate_posterior
from tools.E338_independent_causal_reference import fit_reference,source_word
T=time.perf_counter();reg=load('data/metadata/E344_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
R=Path('results/E344/math_v1');assert not (R/'validation.json').exists()
def dec(v):
 if isinstance(v,list) and len(v)==2 and all(isinstance(x,int) and not isinstance(x,bool) for x in v):return F(*v)
 if isinstance(v,list):return [dec(x) for x in v]
 if isinstance(v,dict):return {k:dec(x) for k,x in v.items()}
 return v
projected={}
for r in dec(load(R/'projection.json')):
 name=r['profile'];rows={};receipt={}
 for row,values in PROFILES[name].items():
  numerical={k:float(q) for k,q in values.items()};raw={k:F(v) for k,v in numerical.items()};s=sum(raw.values(),F());rows[row]={k:v/s for k,v in raw.items()};receipt[row]=dict(numerical_values=numerical,raw_rational_values=raw,raw_row_sum=s,projected_over_raw_ratio=1/s);assert abs(1/s-1)<=F(1,10**12) and sum(rows[row].values(),F())==1
 assert r['rows']==rows and r['receipt']==receipt;projected[name]=rows
ending=fit_reference(DATASETS['MIXED']);cache={(p,x,y):enumerate_posterior(rows,x,y)['probability'] for p,rows in projected.items() for x in words(2) for y in words(3)};records=[dec(r) for r in readgz(R/'cases.jsonl.gz')];assert len(records)==630
assert {(r['profile'],r['pool_index'],r['previous'],r['target']) for r in records}=={(p,i,x,y) for p in PROFILES for i in range(2) for x in words(2) for y in words(3)}
supported=fallback=0
for r in records:
 p,x,y=r['profile'],r['previous'],r['target'];pool=POOLS[r['pool_index']];matching={word:n for word,n in sorted(pool.items()) if len(word)==len(x) and word[-1:]==x[-1:]};N=sum(matching.values());support=dict(previous_length=len(x),previous_ending=x[-1] if x else '$',matched=bool(N),branch='MATCHED' if N else 'BOTH_ENDING_FALLBACK',pool_occurrences=N,pool_distinct_words=len(matching),previous_in_training_pool=x in pool,word_frequencies=matching)
 e=source_word(ending,x,y,True);edit=cache[p,x,y];local=reference=e
 if N:
  local=F(3,4)*e+F(1,4)*edit;pooled=sum((F(n,N)*cache[p,parent,y] for parent,n in matching.items()),F());reference=F(3,4)*e+F(1,4)*pooled;supported+=1
 else:fallback+=1
 assert r['support']==support and r['word']==dict(ENDING=e,EDIT=edit,LOCAL=local,POOL=reference)
fixtures=load(R/'fixtures.json');assert fixtures==dict(tests=8,failures=0,errors=0,pass_=True);math_seconds=time.perf_counter()-T;prior=prior_checks();dump(R/'validation.json',dict(status='pass',qualification_pass=True,cases=630,exact_word_probability_checks=2520,projection_profiles=3,scientific_fixtures=8,supported_case_records=supported,fallback_case_records=fallback,no_fresh_draws_yet=True,independent_enumeration_no_producer_import=True,math_seconds=math_seconds,total_seconds=time.perf_counter()-T,prior_unique_hash_checks=len(prior)));print('630 independent projected-density/pool cases PASS; fresh draw gate ready')
