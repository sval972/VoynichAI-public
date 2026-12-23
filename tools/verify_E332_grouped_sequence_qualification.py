from pathlib import Path
from fractions import Fraction as F
from itertools import product
from math import prod,lcm,log2
from hashlib import sha256
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.E269_control_spec import encode
from tools.E326_control_spec import CASES
from tools.research_checkpoint_helpers import check_guard
T=time.perf_counter();R=Path('results/E332/v1');reg=load('data/metadata/E332_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
check_guard('E332_grouped_sequence_qualification_v1');assert load(R/'fixtures.json')==dict(tests=20,failures=0,errors=0,pass_=True)
def receipt(p):
 n=p.numerator;d=p.denominator;nb=(n.bit_length()+7)//8;db=(d.bit_length()+7)//8;data=b'VRF1'+nb.to_bytes(8,'big')+n.to_bytes(nb,'big')+db.to_bytes(8,'big')+d.to_bytes(db,'big')
 return dict(encoding='VRF1_unsigned_big_endian_length8_normalized_Fraction',sha256=sha256(data).hexdigest(),numerator_bits=n.bit_length(),denominator_bits=d.bit_length(),display_log2_probability=log2(n)-log2(d) if n else None)
def direct(rows,weights,obs):
 counts=tuple(obs.count(i) for i in range(len(rows[0])));LL=[prod((row[i]**n for i,n in enumerate(counts) if n),start=F(1)) for row in rows];mixture=sum((w*p for w,p in zip(weights,LL)),F())/sum(weights);groups={}
 for i,row in enumerate(rows):groups.setdefault(lcm(*(p.denominator for p in row)),[]).append(i)
 return dict(counts=counts,sequence_length=len(obs),sequence_probability=receipt(mixture),maximum_profile_probability=receipt(max(LL)),groups=[dict(denominator=d,profile_indices=ids,weighted_probability=receipt(sum((weights[i]*LL[i] for i in ids),F())),maximum_probability=receipt(max(LL[i] for i in ids))) for d,ids in sorted(groups.items())])
def compare(actual,expected):
 a=encode(actual);b=encode(expected)
 for k in ('sequence_probability','maximum_profile_probability'):
  x=a[k].pop('display_log2_probability');y=b[k].pop('display_log2_probability');assert (x is None and y is None) or (x is not None and y is not None and abs(x-y)<=1e-8)
 for r,s in zip(a['groups'],b['groups']):
  for k in ('weighted_probability','maximum_probability'):
   x=r[k].pop('display_log2_probability');y=s[k].pop('display_log2_probability');assert (x is None and y is None) or (x is not None and y is not None and abs(x-y)<=1e-8)
 assert a==b
nodes=0;likelihood_terms=0
for ci,case in enumerate(CASES):
 saved=readgz(R/f'case_{ci}.jsonl.gz');width=len(case['rows'][0]);expected_obs=tuple(x for n in range(case['length']+1) for x in product(range(width),repeat=n));assert len(saved)==len(expected_obs)
 for r,obs in zip(saved,expected_obs):assert r['observations']==list(obs);compare(r['result'],direct(case['rows'],(3,1),obs));nodes+=1;likelihood_terms+=2
 assert time.perf_counter()-T<=900
rows={name:tuple(tuple(F(*p) for p in r['conditional']) for r in readgz(path)) for name,path in (('NULL48','results/E324/v1/candidate_profiles.jsonl.gz'),('ALT432','results/E331/v1/alternative_profiles.jsonl.gz'))};records=0
for n in (0,1,2,8,64,192,512):
 for pattern in ('ZERO','LAST','CYCLE'):
  obs=tuple(0 if pattern=='ZERO' else 20 if pattern=='LAST' else i%21 for i in range(n));saved=readgz(R/f'benchmark_{n}_{pattern}.jsonl.gz');assert len(saved)==2
  for r,(name,values) in zip(saved,rows.items()):assert (r['length'],r['pattern'],r['model'])==(n,pattern,name);compare(r['result'],direct(values,(24,)*len(values),obs));records+=1;likelihood_terms+=len(values)
  dump(R/'audit_progress.json',dict(nodes=nodes,long_model_records=records,length=n,pattern=pattern,seconds=time.perf_counter()-T));assert time.perf_counter()-T<=900
assert nodes==982 and records==42;s=load(R/'producer_summary.json');assert s['nodes']==982 and s['long_model_records']==42 and s['main_probability_receipts']==84 and s['input_profiles']==dict(NULL48=48,ALT432=432) and s['operational'];numerical=time.perf_counter()-T
pred=dict(all20_fixtures_982_nodes_weighted_group_bindings_exact=True,all21_long_sequences_84_main_probability_receipts_exact=True,operational_producer300_independent900_peak1GiB=s['operational'] and numerical<=900);prior=prior_checks();dump(R/'validation.json',dict(status='pass',predictions=pred,joint_qualification_pass=all(pred.values()),nodes=982,scientific_fixtures=20,long_sequences=21,long_model_records=42,main_probability_receipts=84,individual_direct_row_likelihoods=likelihood_terms,independent_direct_Fraction_products_no_grouped_or_inference_import=True,exact_receipts_reconstructible_from_preserved_inputs=True,display_log_tolerance_bits=1e-8,numerical_seconds=numerical,prior_unique_hash_checks=len(prior),total_seconds=time.perf_counter()-T));print(dict(status='pass',nodes=982,long_records=42))
