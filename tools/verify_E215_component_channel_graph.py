from pathlib import Path
from fractions import Fraction as F
from itertools import product
from collections import defaultdict
import sys,subprocess,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.run_E211_context_graph import BOOK,profiles,queries,serialize
O=Path('results/E215/v1');reg=load('data/metadata/E215_preregistration.json')
for p,h in {**reg['code'],**reg['inputs']}.items():assert sha(p)==h
assert sha(reg['protocol'])==reg['sha256'] and not (O/'validation.json').exists()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_component_channel_graph'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 20 tests' in q.stderr
begin=time.perf_counter();profiles_by={a:(b,c) for a,b,c in profiles()};questions=queries();paths_checked=0

def components(text):
 if not text:return [()]
 ans=[]
 for glyph,values in BOOK.items():
  if text.startswith(glyph):
   for plain in values:
    for rest in components(text[len(glyph):]):ans.append((plain,)+rest)
 return ans

def oracle(tokens,start,transition,rate,enabled=True):
 global paths_checked
 paths=[];choices=[components(t) for t in tokens]
 for groups in product(*choices):
  parts=[x for g in groups for x in g];plain=''.join(parts);score=F(1);previous=None
  for letter in plain:score*=start[letter] if previous is None else transition[previous,letter];previous=letter
  if enabled and parts:
   for i,part in enumerate(parts):score*=(F(1) if i==len(parts)-1 else F(17,36)) if len(part)==1 else F(19,36)
   score*=rate**(len(parts)-len(tokens))*(1-rate)**(len(tokens)-1)
  if score>0:paths.append((plain,score))
 paths_checked+=len(paths);mass=sum((w for p,w in paths),F(0));best=max((w for p,w in paths),default=None);winning=[p for p,w in paths if w==best];lo=min(winning,default=None);hi=max(winning,default=None);selected=sum((w for p,w in paths if p==lo),F(0))
 return dict(tokens=tokens,paths=len(paths),total_weight=serialize(mass),best_path_weight=serialize(best),best_paths=len(winning),best_plaintext_minimum=lo,best_plaintext_maximum=hi,unique_best_plaintext=bool(paths) and lo==hi,selected_plaintext=lo,selected_stream_weight=serialize(selected),selected_stream_conditional_mass=serialize(selected/mass) if paths else None,score_scope='ideal component and separator score; not finite-deck likelihood or maximum aggregated plaintext')
rows=load(O/'grid.json');assert len(rows)==2907
zero=True;one=True;positive=True
for k,z in enumerate(rows):
 start,transition=profiles_by[z['profile']];rate=F(*z['rate']);tokens=questions[z['index']];expected=oracle(tokens,start,transition,rate);assert z['result']==expected,(k,z['profile'],tokens)
 if rate==0:zero &= z['result']['paths']==(1 if not tokens else __import__('math').prod(len(BOOK.get(t,[])) for t in tokens))
 if rate==1 and len(tokens)>1:one &= z['result']['paths']==0
 if 0<rate<1:
  positive &= z['result']['paths']==next(p['result']['paths'] for p in load('results/E211/v1/grid.json') if p['profile']==z['profile'] and p['index']==z['index'])
 if k%100==0:dump(O/'audit_progress.json',dict(cases=k,seconds=time.perf_counter()-begin))
 if time.perf_counter()-begin>1200:dump(O/'audit_incomplete.json',dict(cases=k,gates_not_scored=True));sys.exit(2)
old=load('results/E211/v1/grid.json');disabled=load(O/'disabled.json');assert len(disabled)==len(old)==969
for a,b in zip(disabled,old):
 aa=dict(a['result']);bb=dict(b['result']);aa.pop('score_scope');bb.pop('score_scope');assert aa==bb and (a['profile'],a['index'])==(b['profile'],b['index'])
longs=load(O/'long.json');longfacts=[]
for z in longs:
 n=z['length'];count=[1,2];mass=[F(1),F(2),4*F(17,36)*F(3,100)+1+F(19,36)]
 for i in range(2,n+1):count.append(2*count[-1]+2*count[-2])
 for i in range(3,n+1):mass.append(2*F(17,36)*F(3,100)*mass[-1]+F(3,100)*mass[-2])
 r=z['result'];assert r['paths']==count[n]>2**64 and r['total_weight']==serialize(mass[n]);longfacts.append(dict(length=n,count_exact=True,total_mass_exact=True))
assert zero and one and positive
prior=prior_checks();dump(O/'summary.json',dict(gates=dict(exhaustive_oracle=True,disabled_E211_exact=True,zero_single_component=zero,rate_one_observed_separator_impossible=one,positive_all_alternatives=positive,long_exact=True),joint_mathematical_qualification=True,cases=2907,disabled=969,long=2,positive_paths_enumerated=paths_checked,no_corpus_or_native=True,not_full_encoder_likelihood=True));dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=20,exact_generated_cases=2907,disabled_E211_cases=969,oracle_direct_literal_matches=True,shared_production_graph=False,long_recurrence=longfacts,positive_paths_enumerated=paths_checked,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(load(O/'summary.json'))