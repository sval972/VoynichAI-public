from pathlib import Path
from fractions import Fraction as F
from itertools import product
from collections import defaultdict
import sys,time,subprocess
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.run_E211_context_graph import serialize

O=Path('results/E227/v1');reg=load('data/metadata/E227_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'validation.json').exists();begin=time.perf_counter()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_trigram_channel_graph','tests.test_component_channel_graph'],capture_output=True,text=True)
assert q.returncode==0 and 'Ran 43 tests' in q.stderr,(q.stdout,q.stderr)
# Literal independent catalog, profiles, queries and full-character scoring.
BOOK={'x':['a','b'],'y':['b'],'xx':['aa','b'],'xy':['ab']}
P={'uniform':({'a':F(1),'b':F(1)},{p:F(1) for p in product('ab',repeat=2)}),'a_favored':({'a':F(2),'b':F(1,2)},{('a','a'):F(3,2),('a','b'):F(1,3),('b','a'):F(2,5),('b','b'):F(5,4)}),'b_favored':({'a':F(1,2),'b':F(2)},{('a','a'):F(5,4),('a','b'):F(2,5),('b','a'):F(1,3),('b','b'):F(3,2)})}
small=[''.join(p) for n in range(1,4) for p in product('xy',repeat=n)]
Q=[[]]+[[''.join(p)] for n in range(1,7) for p in product('xy',repeat=n)]+[[a,b] for a in small for b in small]
T={name:{p:F(1) if name=='uniform' else F(((i+2)*(j+3)*(k+5))%19+1,25) for (i,j,k),p in zip(product(range(2),repeat=3),product('ab',repeat=3))} for name in P}
assert len(Q)==323

def context(history,plain,order,name):
    start,pair=P[name];weight=F(1)
    for a in plain:
        if not history:weight*=start[a]
        elif order==2 or len(history)==1:weight*=pair[history[-1],a]
        else:weight*=T[name][history[-2],history[-1],a]
        history=(history+a)[-(order-1):]
    return weight,history

def components(text):
    if not text:return [()]
    return [(plain,)+rest for glyph,values in BOOK.items() if text.startswith(glyph) for plain in values for rest in components(text[len(glyph):])]

paths_checked=0
def oracle(tokens,order,name,rate,enabled):
    global paths_checked
    paths=[]
    for groups in product(*(components(t) for t in tokens)):
        parts=[p for g in groups for p in g];plain=''.join(parts);weight,_=context('',plain,order,name)
        if enabled and parts:
            for j,p in enumerate(parts):weight*=((F(1) if j==len(parts)-1 else F(17,36)) if len(p)==1 else F(19,36))
            weight*=rate**(len(parts)-len(tokens))*(1-rate)**(len(tokens)-1)
        if weight:paths.append((plain,weight))
    paths_checked+=len(paths);mass=sum((w for p,w in paths),F(0));best=max((w for p,w in paths),default=None)
    win=[p for p,w in paths if w==best];lo=min(win,default=None);hi=max(win,default=None);selected=sum((w for p,w in paths if p==lo),F(0))
    return dict(tokens=tokens,paths=len(paths),total_weight=serialize(mass),best_path_weight=serialize(best),best_paths=len(win),best_plaintext_minimum=lo,best_plaintext_maximum=hi,unique_best_plaintext=bool(paths) and lo==hi,selected_plaintext=lo,selected_stream_weight=serialize(selected),selected_stream_conditional_mass=serialize(selected/mass) if paths else None)

def clean(x):return {k:v for k,v in x.items() if k!='score_scope'}
rows=load(O/'grid.json');disabled=load(O/'disabled.json');assert len(rows)==5814 and len(disabled)==1938
old={(z['profile'],tuple(z['rate']),z['index']):clean(z['result']) for z in load('results/E215/v1/grid.json')}
oldoff={(z['profile'],z['index']):clean(z['result']) for z in load('results/E215/v1/disabled.json')}
comparisons=0;uniformcomparisons=0
for index,z in enumerate(rows+disabled):
    enabled=index<len(rows);rate=F(*z['rate']) if enabled else F(3,100)
    expected=oracle(Q[z['index']],z['order'],z['profile'],rate,enabled)
    assert clean(z['result'])==expected,(index,z['order'],z['profile'])
    if z['order']==2 or z['profile']=='uniform':
        baseline=old[(z['profile'],tuple(serialize(rate)),z['index'])] if enabled else oldoff[(z['profile'],z['index'])]
        assert clean(z['result'])==baseline
        if z['order']==2:comparisons+=1
        else:uniformcomparisons+=1
    if index%100==0:dump(O/'audit_progress.json',dict(cases=index+1,positive_paths=paths_checked,seconds=time.perf_counter()-begin))
    if time.perf_counter()-begin>1200:dump(O/'audit_incomplete.json',dict(cases=index+1,gates_not_scored=True));sys.exit(2)
assert paths_checked==103524 and comparisons==3876 and uniformcomparisons==1292

# Independent forward recurrence over literal component catalog: retain numeric
# states only. Never prune lexical prefixes with different emitted lengths.
def forward_long(n,order,name,target=None):
    dp=[{} for _ in range(n+1)];dp[0][('',0) if target is not None else '']=(1,F(1),F(1),1)
    for pos in range(n):
        for state,(count,mass,best,bestcount) in list(dp[pos].items()):
            history,j=state if target is not None else (state,None)
            for glyph,outputs in BOOK.items():
                if set(glyph)!={'x'} or pos+len(glyph)>n:continue
                end=pos+len(glyph)
                for plain in outputs:
                    if target is not None and not target.startswith(plain,j):continue
                    weight,last=context(history,plain,order,name)
                    weight*=((F(1) if end==n else F(17,36)) if len(plain)==1 else F(19,36))
                    if end<n:weight*=F(3,100)
                    newstate=(last,j+len(plain)) if target is not None else last
                    c,m,s,k=dp[end].get(newstate,(0,F(0),None,0));score=best*weight
                    if s is None or score>s:s=score;k=bestcount
                    elif score==s:k+=bestcount
                    dp[end][newstate]=(c+count,m+mass*weight,s,k)
    terminal=[v for k,v in dp[n].items() if target is None or k[1]==len(target)]
    count=sum(v[0] for v in terminal);mass=sum((v[1] for v in terminal),F(0));best=max((v[2] for v in terminal),default=None);bestcount=sum(v[3] for v in terminal if v[2]==best)
    return count,mass,best,bestcount

longs=load(O/'long.json');assert len(longs)==12;facts=[]
oldlong={z['length']:clean(z['result']) for z in load('results/E215/v1/long.json')}
for z in longs:
    n=z['length'];r=z['result'];order=z['order'];name=z['profile']
    count,mass,best,k=forward_long(n,order,name)
    assert (count,serialize(mass),serialize(best),k)==(r['paths'],r['total_weight'],r['best_path_weight'],r['best_paths'])
    _,selected,selectedbest,_=forward_long(n,order,name,r['selected_plaintext'])
    assert serialize(selected)==r['selected_stream_weight'] and selectedbest==best
    assert serialize(selected/mass)==r['selected_stream_conditional_mass']
    if name=='uniform':
        C=[1,2];D=[F(1),F(2),4*F(17,36)*F(3,100)+1+F(19,36)]
        for i in range(2,n+1):C.append(2*C[-1]+2*C[-2])
        for i in range(3,n+1):D.append(2*F(17,36)*F(3,100)*D[-1]+F(3,100)*D[-2])
        assert count==C[n] and mass==D[n] and clean(r)==oldlong[n]
    facts.append(dict(order=order,profile=name,length=n,numeric_forward_exact=True,selected_mass_and_best_path_exact=True,full_independent_lex_extrema=False))
    if time.perf_counter()-begin>1200:dump(O/'audit_incomplete.json',dict(stage='long',gates_not_scored=True));sys.exit(2)
gates=dict(all_short_literal_oracles=True,order2_E215_exact=True,history_components_and_barriers=True,path_and_aggregated_stream_distinction=True,long_numeric_mass_exact=True,invalid_empty_boundary_fixtures=True)
prior=prior_checks();dump(O/'summary.json',dict(gates=gates,joint_mathematical_qualification=all(gates.values()),cases=5814,disabled=1938,long=12,positive_paths_enumerated=paths_checked,old_order2_fields_exact=comparisons,uniform_order3_fields_exact=uniformcomparisons,long_full_independent_lex_extrema_qualified=False,no_corpus_or_native=True,not_full_encoder_likelihood=True))
dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=43,oracle_production_graph_imported=False,exact_short_cases=7752,positive_paths_enumerated=paths_checked,old_order2_fields_exact=comparisons,uniform_order3_fields_exact=uniformcomparisons,long_numeric_forward_facts=facts,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(load(O/'summary.json'))
