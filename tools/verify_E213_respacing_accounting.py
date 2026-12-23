"""Independent composition and binomial/closed-form oracle; no production accounting imports."""
from pathlib import Path
from fractions import Fraction as F
from itertools import product
from collections import defaultdict
from math import comb
import ast,sys,subprocess
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.run_E211_context_graph import serialize
from src.statistics.naibbe_table_audit import source_functions
O=Path('results/E213/v1');r=load('data/metadata/E213_preregistration.json')
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
assert sha(r['protocol'])==r['sha256'] and not (O/'validation.json').exists()
test=subprocess.run([sys.executable,'-m','unittest','tests.test_respacing_accounting'],capture_output=True,text=True);assert test.returncode==0 and 'Ran 12 tests' in test.stderr
q=F(17,36);b=1-q
def closed(n):
 if not n:return {0:F(1)}
 values={}
 for t in range((n+1)//2,n+1):
  k=n-t;u=2*t-n;p=F(0)
  if k:p+=comb(t-1,k-1)*q**u*b**k
  if u:p+=comb(t-1,k)*q**(u-1)*b**k
  if p:values[t]=p
 assert sum(values.values())==1
 return values
def complete(n,rate):
 T=closed(n);M=defaultdict(F)
 for t,p in T.items():
  if not t:M[0]+=p;continue
  for m in range(1,t+1):M[m]+=p*comb(t-1,m-1)*(1-rate)**(m-1)*rate**(t-m)
 M={k:v for k,v in M.items() if v};mt=sum(t*p for t,p in T.items());vt=sum(t*t*p for t,p in T.items())-mt*mt
 mm=sum(m*p for m,p in M.items());vm=sum(m*m*p for m,p in M.items())-mm*mm
 return dict(length=n,rate=serialize(rate),ordinary={str(k):serialize(p) for k,p in T.items()},visible={str(k):serialize(p) for k,p in sorted(M.items())},moments=serialize(dict(ordinary_mean=mt,ordinary_variance=vt,visible_mean=mm,visible_variance=vm)),single_visible_probability=serialize(M.get(1,F(0))))
rows=load(O/'distributions.json');assert len(rows)==66
for z in rows:assert z==complete(z['length'],F(*z['rate'])),z['length']
def compositions(n):
 if not n:return [([],F(1))]
 if n==1:return [([1],F(1))]
 return [([1]+tail,q*p) for tail,p in compositions(n-1)]+[([2]+tail,b*p) for tail,p in compositions(n-2)]
class Queue:
 def __init__(self):self.values=[];self.draws=0
 def random(self):
  if not self.values:raise ValueError('queue exhausted')
  self.draws+=1;return self.values.pop(0)
rngs={};envs={}
for v,file in [('v1','06_naibbe.py'),('v2','07_naibbe_v2.py')]:
 p='data/raw/LR007_naibbe/v2_sources/'+file;tree=ast.parse(Path(p).read_text(encoding='utf-8-sig'));assignment=next(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='RESPACING' for t in n.targets));assert ast.literal_eval(assignment.value)==17
 rngs[v]=Queue();envs[v]=source_functions(p,['respace_plaintext','respace_line'],{'RESPACING':17,'random':rngs[v]})
proof=[];source_calls=0;paths=0;draws=0
for n in range(9):
 for rate in (F(0),F(3,100)):
  T=defaultdict(F);M=defaultdict(F)
  for chunks,p in compositions(n):
   spaces=max(0,len(chunks)-1);masks=[(True,)*spaces] if rate==0 else list(product((False,True),repeat=spaces))
   for mask in masks:
    mass=p
    for keep in mask:mass*=1-rate if keep else rate
    visible=0 if not chunks else 1+sum(mask);T[len(chunks)]+=mass;M[visible]+=mass
    remaining=n;values=[]
    for size in chunks:
     if remaining>1:values.append(0.0 if size==1 else .99)
     remaining-=size
    if rate:values.extend(.99 if keep else 0.0 for keep in mask)
    for version,e in envs.items():
     queue=rngs[version];queue.values=values.copy();queue.draws=0
     ordinary=e['respace_plaintext']('a'*n,pre_plaintext_file=None);assert ordinary==['a'*k for k in chunks]
     cipher=' '.join('x'*k for k in chunks);result=e['respace_line'](cipher,float(rate));assert len(result.split())==visible and not queue.values
     source_calls+=2;draws+=queue.draws
    paths+=1
  assert dict(T)==closed(n)
  expected=complete(n,rate);assert {str(k):serialize(p) for k,p in sorted(M.items())}==expected['visible']
  proof.append(dict(length=n,rate=serialize(rate),ordinary=expected['ordinary'],visible=expected['visible']))
long=load(O/'long.json');assert len(long)==4
for z,n in zip(long,(64,120,256,512)):
 T=closed(n);mt=sum(t*p for t,p in T.items());second=sum(t*t*p for t,p in T.items());vt=second-mt*mt;rate=F(3,100)
 mm=sum((1+(t-1)*(1-rate))*p for t,p in T.items());ms=sum(((t-1)*(1-rate)*rate+(1+(t-1)*(1-rate))**2)*p for t,p in T.items());single=sum(p*rate**(t-1) for t,p in T.items())
 assert z==dict(length=n,moments=serialize(dict(ordinary_mean=mt,ordinary_variance=vt,visible_mean=mm,visible_variance=ms-mm*mm)),single_visible_probability=serialize(single)) and single>0
def frac(v):return F(*v)
get=lambda n,rate:next(z for z in rows if z['length']==n and frac(z['rate'])==rate)
r003=F(3,100);p4=frac(get(4,r003)['single_visible_probability'])
gates=dict(all66_distributions_normalized_and_bounded=True,short_direct_oracle_exact=True,no_single_token_n3plus_without_loss=all(frac(get(n,F(0))['single_visible_probability'])==0 for n in range(3,33)),positive_single_token_with_loss=all(frac(get(n,r003)['single_visible_probability'])>0 for n in range(1,33)),four_letter_single_probability_between_zero_and_one_percent=F(0)<p4<F(1,100),space_loss_reduces_expected_visible_count=all(frac(get(n,r003)['moments']['visible_mean'])<frac(get(n,r003)['moments']['ordinary_mean']) for n in range(2,33)))
assert all(gates.values());dump(O/'source_support_oracle.json',proof);dump(O/'summary.json',dict(gates=gates,joint_qualification=all(gates.values()),distribution_cases=66,short_joint_composition_mask_paths=paths,original_source_function_calls=source_calls,original_source_random_support_draws=draws,long_cases=4,fixtures=12,four_letter_single_probability=serialize(p4),ideal_uniform_model_not_PRNG_seed_ensemble=True,no_native_or_semantic_conclusion=True))
prior=prior_checks();g=load('logs/storage_resume_2026_10_03/E213_respacing_accounting_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),cases66_exact=True,independent_closed_form_distribution=True,direct_composition_and_boundary_mask_oracle_paths=paths,original_source_function_calls=source_calls,fixtures=12,long_cases=4,prior_unique_hash_checks=len(prior)))
print(load(O/'summary.json'))
