from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict
from itertools import permutations
import sys,time,subprocess
sys.path.insert(0,str(Path.cwd()))
from sympy import factorint
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.run_E211_context_graph import serialize
O=Path('results/E219/v1');reg=load('data/metadata/E219_preregistration.json')
for p,h in {**reg['code'],**reg['inputs']}.items():assert sha(p)==h
assert sha(reg['protocol'])==reg['sha256'] and not (O/'validation.json').exists()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_exact_positional_entropy'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 18 tests' in q.stderr
begin=time.perf_counter()
def add(*terms):
 out=defaultdict(F)
 for c,s in terms:
  for p,v in s.items():out[p]+=c*v
 return {p:v for p,v in out.items() if v}
def ent(weights):
 N=sum(weights);out=defaultdict(F)
 for v in weights:
  if not v:continue
  probability=F(v)/N
  for p,e in factorint(probability.numerator).items():out[str(p)]-=probability*int(e)
  for p,e in factorint(probability.denominator).items():out[str(p)]+=probability*int(e)
 return {p:v for p,v in out.items() if v}
def cond(events):
 counts=defaultdict(lambda:defaultdict(F))
 for x,y,w in events:counts[x][y]+=w
 total=sum((sum(v.values()) for v in counts.values()),F(0));return add(*[(sum(v.values())/total,ent(list(v.values()))) for v in counts.values() if sum(v.values())])
base=load(O/'base.json');assert len(base)==18;expect=[]
for index,z in enumerate(base):
 p=F(*z['p']);shuffle=z['mode']=='within_word_shuffle';H=ent([p,1-p]);marg=add((1,{'2':F(2)}),(F(1,4),H));common=add((F(1,2),H));raw=add((F(1,3),H));h2=add((1,{'3':F(1)}),(F(1,4),H)) if shuffle else common;h3=add((1,{'2':F(1)}),(F(1,4),H)) if shuffle else common
 theoretical=dict(positional=[marg]*4 if shuffle else [{},{},{},H],marginal=marg,common_target_positions=[3,4],common_bigram=h2,common_trigram=h3,common_gain=add((1,h2),(-1,h3)),raw_bigram_positions=[2,3,4],raw_trigram_positions=[3,4],raw_bigram=h2 if shuffle else raw,raw_trigram=h3,raw_difference=add((1,h2 if shuffle else raw),(-1,h3)))
 words={}
 for word,mass in [('qroa',p),('qrob',1-p)]:
  if not mass:continue
  variants=[''.join(t) for t in permutations(word)] if shuffle else [word]
  for w in variants:words[w]=mass/len(variants)
 assert z['word_distribution']==serialize(words) and z['measurement']==serialize(theoretical) and z['source_binary_entropy']==serialize(H) and z['index']==index
 two=[];three=[];rawtwo=[];positions=[defaultdict(F) for _ in range(4)];marginal=defaultdict(F)
 for word,mass in words.items():
  for i,c in enumerate(word):positions[i][c]+=mass;marginal[c]+=mass
  for i in (2,3):two.append((word[i-1],word[i],mass));three.append((word[i-2:i],word[i],mass))
  for i in (1,2,3):rawtwo.append((word[i-1],word[i],mass))
 assert cond(two)==h2 and cond(three)==h3 and cond(rawtwo)==(h2 if shuffle else raw)
 assert [ent(list(v.values())) for v in positions]==theoretical['positional'] and ent(list(marginal.values()))==marg
 cycle=None
 if not shuffle:
  b2=[];b3=[]
  for before,bmass in words.items():
   for after,amass in words.items():
    stream=before+after
    for i in (4,5,6,7):b2.append((stream[i-1],stream[i],bmass*amass));b3.append((stream[i-2:i],stream[i],bmass*amass))
  expected=add((F(1,4),H));assert cond(b2)==cond(b3)==expected;cycle=dict(bigram=expected,trigram=expected,gain={})
 assert z['original_IID_stream']==serialize(cycle);expect.append((serialize(theoretical),serialize(cycle)))
renames=load(O/'renamed.json');assert len(renames)==2160;seen=set()
for z in renames:
 mapping=z['mapping'];assert set(mapping)==set(mapping.values())==set('qroab');key=(z['base_index'],tuple(mapping[x] for x in 'qroab'));assert key not in seen;seen.add(key);assert (z['measurement'],z['original_IID_stream'])==expect[z['base_index']]
assert all(sum(z['base_index']==i for z in renames)==120 for i in range(18))
prior=prior_checks();dump(O/'summary.json',dict(gates=dict(all_base_exact=True,all_renaming_exact=True,label_bijection_invariant=True,common_coded_zero_shuffle_positive=True,raw_changed_cohort_difference_exact=True,original_stream_information_rate_exact=True),joint_mathematical_qualification=True,base_cases=18,renamed_cases=2160,source_free=True,no_claim_about_LR013_unexamined_estimator=True));dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=18,base_closed_forms_and_direct_weighted_contexts=18,renamings=2160,independent_SymPy_factorization=True,shared_production_entropy_or_generator=False,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(load(O/'summary.json'),flush=True)