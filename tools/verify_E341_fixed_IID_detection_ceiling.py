from pathlib import Path
from fractions import Fraction as F
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.E269_control_spec import encode
from tools.E341_detection_ceiling_spec import *
from tools.research_checkpoint_helpers import check_guard
T=time.perf_counter();R=Path('results/E341/v1');reg=load('data/metadata/E341_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
check_guard('E341_fixed_IID_detection_ceiling_v1');assert load(R/'fixtures.json')==dict(tests=8,failures=0,errors=0,pass_=True)
def bound(p,q,n,alpha):
 factor=sum((b*b/a for a,b in zip(p,q)),F());single=factor-1;delta=factor**n-1;scaled=delta.numerator*SCALE*SCALE//delta.denominator;lo=0;hi=1<<((scaled.bit_length()+1)//2)
 while lo+1<hi:
  mid=(lo+hi)//2
  if mid*mid<=scaled:lo=mid
  else:hi=mid
 lower=F(lo,SCALE);upper=lower if lower*lower==delta else F(lo+1,SCALE);assert lower*lower<=delta<=upper*upper and upper-lower<=F(1,SCALE);tv=min(F(1),upper/2)
 return dict(samples=n,alpha=alpha,one_observation_chi_square=single,product_chi_square=delta,sqrt_scale=SCALE,sqrt_lower=lower,sqrt_upper=upper,total_variation_upper=tv,refusal_power_upper=min(F(1),alpha+tv))
nodes=[];rows=[];events=[]
for ti,(p,q,max_n,event_n) in enumerate(TOYS):
 level=[dict(toy=ti,n=0,sequence=(),null=F(1),true=F(1))]
 for n in range(max_n+1):
  if n:level=[dict(toy=ti,n=n,sequence=(*r['sequence'],i),null=r['null']*p[i],true=r['true']*q[i]) for r in level for i in range(len(p))]
  nodes.extend(level);assert sum(r['null'] for r in level)==sum(r['true'] for r in level)==1;delta=sum((r['true']**2/r['null'] for r in level),F())-1;tv=sum((abs(r['true']-r['null']) for r in level),F())/2;ceilings=[]
  for alpha in ALPHAS:
   c=bound(p,q,n,alpha);assert c['product_chi_square']==delta and tv<=c['total_variation_upper'];ceilings.append(c)
   if n<=event_n:
    for mask in range(2**len(level)):
     P=Q=F()
     for i,r in enumerate(level):
      if (mask>>i)&1:P+=r['null'];Q+=r['true']
     if P<=alpha:assert Q<=alpha+tv and Q<=c['refusal_power_upper']
     events.append(dict(toy=ti,n=n,alpha=alpha,event_mask=mask,null_event_probability=P,true_event_probability=Q,admissible_size=P<=alpha,power_upper=c['refusal_power_upper']))
  rows.append(dict(toy=ti,n=n,nodes=len(level),null_total=F(1),true_total=F(1),direct_product_chi_square=delta,direct_total_variation=tv,ceilings=ceilings))
assert (len(nodes),len(rows),len(events))==(247,17,2156);assert readgz(R/'toy_nodes.jsonl.gz')==encode(nodes) and readgz(R/'toy_rows.jsonl.gz')==encode(rows) and readgz(R/'toy_event_rows.jsonl.gz')==encode(events)
null=readgz(Path('results/E324/v1/candidate_profiles.jsonl.gz'));outside=readgz(Path('results/E334/v1/outside_profiles.jsonl.gz'));records=[];by_n={n:[] for n in SIZES}
for ki in range(24):
 p=null[ki];q=outside[ki];assert p['source']==0 and p['key_index']==q['key_index']==ki and q['kind']=='close_channel' and p['literal_map']==q['literal_map'] and p['word_counts']==q['word_counts'] and q['epsilon']==[9,40];P=tuple(F(*v) for v in p['conditional']);Q=tuple(F(*v) for v in q['conditional']);assert len(P)==len(Q)==21 and min(P)>0 and min(Q)>0 and sum(P)==sum(Q)==1
 for n in SIZES:
  c=bound(P,Q,n,F(1,20));records.append(dict(key_index=ki,null_profile_index=p['index'],outside_profile_index=q['index'],null_conditional=P,true_conditional=Q,ceiling=c));by_n[n].append(c)
 dump(R/'audit_progress.json',dict(profiles=ki+1,records=len(records),seconds=time.perf_counter()-T));assert time.perf_counter()-T<=300
assert readgz(R/'profile_ceilings.jsonl.gz')==encode(records)
invariant=all(all(r==rr[0] for r in rr) for rr in by_n.values());ceiling=max(r['refusal_power_upper'] for r in by_n[512]);numerical=time.perf_counter()-T;s=load(R/'producer_summary.json');pred=dict(all247_nodes_17_moments_2156_events_8_fixtures_exact=True,all120_profile_records_and_rational_certificates_exact=True,all24_key_ceilings_invariant_each_checkpoint=invariant,n512_refusal_power_ceiling_below_half=ceiling<F(1,2),operational_producer300_independent300_peak1GiB=s['operational'] and numerical<=300)
dump(R/'ceiling_summary.json',encode(dict(alpha=F(1,20),profiles=24,checkpoint_bounds={str(n):rr[0] for n,rr in by_n.items()},maximum512power_ceiling=ceiling,all24key_permutations_invariant=invariant,no_observed_refusal_count_used=True)))
prior=prior_checks();dump(R/'validation.json',dict(status='pass',predictions=pred,joint_ceiling_diagnostic_pass=all(pred.values()),toy_nodes=247,toy_moments=17,toy_event_comparisons=2156,profile_records=120,scientific_fixtures=8,independent_sequence_moments_binary_search_roots_no_producer_ceiling_import=True,numerical_seconds=numerical,prior_unique_hash_checks=len(prior),total_seconds=time.perf_counter()-T));print(dict(status='pass',gates=pred))
