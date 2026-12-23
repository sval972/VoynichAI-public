from pathlib import Path
from fractions import Fraction as F
from itertools import product
from collections import defaultdict
from math import log
import sys,time,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.E295_forward_reference import evidence,source_tables,source_probability
from tools.E307_control_spec import CASES
from tools.research_checkpoint_helpers import check_guard
T=time.perf_counter();R=Path('results/E307/v1');reg=load('data/metadata/E307_preregistration.json');areg=load('data/metadata/E307_audit_registration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256'],**areg['code']}.items():assert sha(p)==h,p
assert check_guard('E307_prefix_partition_qualification_v1')['worker_returncode']==0;assert load(R/'execution_binding.json')['registration_sha256']==sha('data/metadata/E307_preregistration.json');assert load(R/'fixtures.json')==dict(tests=8,errors=0,failures=0,pass_=True);records=readgz(R/'qualification_records.jsonl.gz');assert len(records)==64;terms=parts=0;maxp=maxz=maxlog=maxmom=0.
for r,case in zip(records,CASES):
 assert r['index']==case['index'];c=case['channel'];wc=case['word_counts'];raw=case['observation'];A,table=source_tables(wc,F(1,10));expected=defaultdict(F);count=0
 for length in range(1,c['bound']+1):
  for chars in product(A,repeat=length):
   word=''.join(chars);mask=tuple(i for i,(s,u) in enumerate(c['rules']) if word.startswith(s));expected[length,mask]+=source_probability(word,table);count+=1
 actual={ast.literal_eval(k):v for k,v in r['partitions'].items()};assert actual.keys()==expected.keys();pe=max(abs(actual[k]-float(v)) for k,v in expected.items());assert pe==r['maximum_partition_error'] and pe<=1e-12;ref=evidence(raw,wc,F(1,10),c);a=r['analysis'];assert a['supported']==ref['supported'] and a['arithmetic']=='BINARY64_PREFIX_PARTITION_APPROXIMATE_NOT_EXACT';ze=abs(a['evidence']-float(ref['evidence']));le=abs(log(a['evidence'])-(log(ref['evidence'].numerator)-log(ref['evidence'].denominator))) if ref['supported'] else 0.;me=abs(a['chosen_literals']-float(ref['chosen_literals']))
 for key in ('chosen_rules','chosen_background'):
  assert len(a[key])==len(ref[key]);me=max(me,*[abs(x-float(y)) for x,y in zip(a[key],ref[key])],0.)
 ctx={ast.literal_eval(k):v for k,v in a['context_counts'].items()};lengths={int(k):v for k,v in a['length_posterior'].items()};assert ctx.keys()==ref['context_counts'].keys() and lengths.keys()==ref['length_posterior'].keys()
 for k,v in ref['context_counts'].items():me=max(me,abs(ctx[k]-float(v)))
 for k,v in ref['length_posterior'].items():me=max(me,abs(lengths[k]-float(v)))
 assert max(ze,le,me)<=1e-10 and (ze,le,me)==(r['absolute_probability_error'],r['absolute_log_error'],r['maximum_moment_error'])
 if a['supported']:
  assert abs(sum(lengths.values())-1)<=1e-9;assert abs(sum(a['chosen_rules'])+sum(a['chosen_background'])+a['chosen_literals']-sum(ctx.values()))<=1e-9;assert abs(a['chosen_literals']+sum(len(s)*v for (s,u),v in zip(c['rules'],a['chosen_rules']))+sum((j%c['bound']+1)*v for j,v in enumerate(a['chosen_background']))-sum(n*v for n,v in lengths.items()))<=1e-9
 assert r['partition_words']==count and r['exact_original_terms']==ref['word_checks'];terms+=ref['word_checks'];parts+=count;maxp=max(maxp,pe);maxz=max(maxz,ze);maxlog=max(maxlog,le);maxmom=max(maxmom,me)
 if time.perf_counter()-T>900:raise RuntimeError('registered independent math cap')
assert terms==462 and parts==480;s=load(R/'summary.json');pred=dict(all64_probability_and_moment_vectors_within_frozen_limits=True,all480_partition_words_EOS_normalization_conservation=True,all8_fixtures_and_positive_underflow_refusal=True,operational_300seconds_1GiB=s['seconds']<=300 and s['memory']['peak_working_set_bytes']<2**30)
for k,v in dict(cases=64,exact_original_terms=terms,partition_original_terms=parts,maximum_partition_error=maxp,maximum_probability_error=maxz,maximum_log_error=maxlog,maximum_moment_error=maxmom,predictions=pred,joint_reference_qualification_pass=all(pred.values())).items():assert s[k]==v,(k,s[k],v)
numerical=time.perf_counter()-T;prior=prior_checks();dump(R/'validation.json',dict(status='pass',predictions=pred,joint_reference_qualification_pass=all(pred.values()),cases=64,exact_original_terms=terms,partition_original_terms=parts,scientific_fixtures=8,no_prefix_trie_backward_or_probability_producer_import=True,prior_unique_hash_checks=len(prior),numerical_seconds=numerical,total_seconds=time.perf_counter()-T));print(load(R/'validation.json'))
