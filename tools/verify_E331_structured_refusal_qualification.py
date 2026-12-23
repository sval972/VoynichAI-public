from pathlib import Path
from fractions import Fraction as F
from itertools import product
from math import prod
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.E269_control_spec import encode
from tools.E331_control_spec import *
from tools.E295_forward_reference import source_tables,source_probability
from tools.E319_raw_mapped_forward_reference import matched_mapped_paths
from tools.research_checkpoint_helpers import check_guard
T=time.perf_counter();R=Path('results/E331/v1');reg=load('data/metadata/E331_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
check_guard('E331_structured_refusal_qualification_v1');assert load(R/'fixtures.json')==dict(tests=16,failures=0,errors=0,pass_=True)
saved=readgz(R/'alternative_profiles.jsonl.gz');assert len(saved)==432;old=readgz('results/E324/v1/candidate_profiles.jsonl.gz');priors=[]
for wc in SOURCES:
 alphabet,table=source_tables(wc,ALPHA);assert alphabet==A;priors.append({word:source_probability(word,table) for word in WORDS})
terms=paths=bins_checked=old_checks=0
for hi,r in enumerate(saved):
 ei,within=divmod(hi,48);si,ki=divmod(within,24);epsilon=EPSILONS[ei];key=KEYS[ki];bins=[]
 for obs in OBS:
  total=F()
  for word in WORDS:
   if len(word)>BOUND*len(obs):continue
   stats=matched_mapped_paths(word,obs,GLYPHS,BOUND,(),epsilon,(),key);total+=priors[si][word]*stats['mass'];terms+=1;paths+=stats['paths']
  bins.append(total);bins_checked+=1
 normalizer=sum(bins,F());row=tuple(p/normalizer for p in bins);assert min(row)>0 and sum(row,F())==1
 expected=dict(index=hi,epsilon_index=ei,epsilon=epsilon,source=si,key_index=ki,literal_map=key,word_counts=SOURCES[si],bins=bins,normalizer=normalizer,conditional=row,description_multiplicity=24);assert r==encode(expected)
 if epsilon==F(1,5):
  previous=old[within];assert previous['conditional']==encode(row) and previous['bins']==encode(bins) and previous['normalizer']==encode(normalizer) and previous['word_counts']==r['word_counts'] and previous['literal_map']==key;old_checks+=1
 if ki==0:assert readgz(R/f'base_{ei}_{si}.jsonl.gz')==encode([dict(source=si,epsilon=epsilon,identity_key=key,bins=bins,normalizer=normalizer)])
 if (hi+1)%24==0:dump(R/'audit_progress.json',dict(profiles_checked=hi+1,original_word_terms=terms,seconds=time.perf_counter()-T))
 assert time.perf_counter()-T<=900
assert (bins_checked,terms,old_checks)==(9072,2393712,48)
def likelihood(row,obs):return prod((row[i] for i in obs),start=F(1))
def general(obs,width):
 counts=tuple(obs.count(i) for i in range(width));a=F(1,2)
 return prod((a+j for n in counts for j in range(n)),start=F(1))/prod((width*a+j for j in range(len(obs))),start=F(1))
def raw(case,obs,weight,threshold):
 width=len(case['rows'][0]);ar=alternative_rows(width);structured=(3*likelihood(ar[0],obs)+likelihood(ar[1],obs))/4;g=general(obs,width);q=weight*structured+(1-weight)*g;best=max(likelihood(row,obs) for row in case['rows'])
 if not best:return dict(supported=False,structured_probability=structured,general_probability=g,alternative_probability=q,best_family_likelihood=F(),e_value=None,refuse=True,reason='zero_support_under_entire_family',threshold=threshold,structured_weight=weight)
 e=q/best;return dict(supported=True,structured_probability=structured,general_probability=g,alternative_probability=q,best_family_likelihood=best,e_value=e,refuse=e>=threshold,reason='threshold_crossed' if e>=threshold else 'not_rejected',threshold=threshold,structured_weight=weight)
nodes=normalizers=prefix_checks=expectation_checks=cross_checks=0;proofs=[]
for ci,case in enumerate(CASES):
 width=len(case['rows'][0]);length=case['length'];expected=[];cache={}
 for n in range(length+1):
  for obs in product(range(width),repeat=n):
   records=[raw(case,obs,w,t) for w in WEIGHTS for t in THRESHOLDS];cache[obs]=records;expected.append(dict(observations=obs,records=records));nodes+=1
 assert readgz(R/f'case_{ci}.jsonl.gz')==encode(expected)
 for wi,w in enumerate(WEIGHTS):
  for n in range(length+1):
   sequences=tuple(product(range(width),repeat=n));assert sum((cache[x][wi*3]['alternative_probability'] for x in sequences),F())==1;normalizers+=1
   for ni,null in enumerate(case['rows']):
    expected_e=sum((likelihood(null,x)*cache[x][wi*3]['e_value'] for x in sequences if cache[x][wi*3]['supported']),F());assert expected_e<=1;expectation_checks+=1
    proofs.append(dict(case=ci,weight=w,length=n,null=ni,expected_e=expected_e))
   if n<length:
    for x in sequences:assert sum((cache[x+(i,)][wi*3]['alternative_probability'] for i in range(width)),F())==cache[x][wi*3]['alternative_probability'];prefix_checks+=1
  for ti,t in enumerate(THRESHOLDS):
   for ni,null in enumerate(case['rows']):
    crossing=sum((likelihood(null,x) for x in product(range(width),repeat=length) if any(cache[x[:n]][wi*3+ti]['refuse'] for n in range(length+1))),F());assert crossing<=1/t;cross_checks+=1
    proofs.append(dict(case=ci,weight=w,null=ni,threshold=t,crossing_probability=crossing,bound=1/t))
assert nodes==982;save_path=R/'exact_bound_proofs.json';dump(save_path,encode(proofs));s=load(R/'producer_summary.json');assert s['profiles']==432 and s['bins']==9072 and s['nodes']==982 and s['records']==8838 and s['operational'];assert time.perf_counter()-T<=900
numerical=time.perf_counter()-T;pred=dict(all9072_bins_2393712_terms_unchanged_E324_slice_exact=True,all16_fixtures_982_nodes_shared_mixture_exact=True,all_normalizers_prefix_expectation_crossing_bounds_exact=True,operational_900seconds_peak1GiB=s['operational'] and numerical<=900);prior=prior_checks()
dump(R/'validation.json',dict(status='pass',predictions=pred,joint_qualification_pass=all(pred.values()),profiles=432,bins_checked=bins_checked,original_word_terms=terms,matched_labelled_paths=paths,unchanged_E324_profiles=old_checks,nodes=nodes,scientific_fixtures=16,normalizers=normalizers,prefix_checks=prefix_checks,expectation_checks=expectation_checks,crossing_checks=cross_checks,independent_raw_forward_and_sequence_products_no_producer_import=True,numerical_seconds=numerical,prior_unique_hash_checks=len(prior),total_seconds=time.perf_counter()-T));print(dict(status='pass',profiles=432,original_terms=terms,anytime_bounds=cross_checks))
