from pathlib import Path
from fractions import Fraction as F
from itertools import product
from collections import defaultdict
import sys,time,subprocess
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.run_E211_context_graph import serialize
O=Path('results/E241/v1');reg=load('data/metadata/E241_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'validation.json').exists();begin=time.perf_counter()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_length_conditioned_channel_graph','tests.test_sparse_trigram_channel_graph','tests.test_trigram_channel_graph'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 61 tests' in q.stderr,(q.stdout,q.stderr)
BOOK={'x':['a','b'],'y':['b'],'xx':['aa','b'],'xy':['ab']};P={'uniform':({'a':F(1),'b':F(1)},{p:F(1) for p in product('ab',repeat=2)}),'a_favored':({'a':F(2),'b':F(1,2)},{('a','a'):F(3,2),('a','b'):F(1,3),('b','a'):F(2,5),('b','b'):F(5,4)}),'b_favored':({'a':F(1,2),'b':F(2)},{('a','a'):F(5,4),('a','b'):F(2,5),('b','a'):F(1,3),('b','b'):F(3,2)})};T={name:{p:F(1) if name=='uniform' else F(((i+2)*(j+3)*(k+5))%19+1,25) for (i,j,k),p in zip(product(range(2),repeat=3),product('ab',repeat=3))} for name in P};small=[''.join(p) for n in range(1,4) for p in product('xy',repeat=n)];Q=[[]]+[[''.join(p)] for n in range(1,7) for p in product('xy',repeat=n)]+[[a,b] for a in small for b in small];assert len(Q)==323
catalog={}
def components(text):
    if text not in catalog:catalog[text]=[()] if not text else [(p,)+tail for glyph,values in BOOK.items() if text.startswith(glyph) for p in values for tail in components(text[len(glyph):])]
    return catalog[text]
def context(h,plain,order,name):
    w=F(1);u,v=P[name]
    for a in plain:
        w*=u[a] if not h else v[h[-1],a] if order==2 or len(h)==1 else T[name][h[-2],h[-1],a];h=(h+a)[-(order-1):]
    return w,h
def oracle(tokens,order,name,rate,enabled):
    bins=defaultdict(list)
    for groups in product(*(components(t) for t in tokens)):
        parts=[p for group in groups for p in group];plain=''.join(parts);w,_=context('',plain,order,name)
        if enabled and parts:
            for j,p in enumerate(parts):w*=((F(1) if j==len(parts)-1 else F(17,36)) if len(p)==1 else F(19,36))
            w*=rate**(len(parts)-len(tokens))*(1-rate)**(len(tokens)-1)
        if w:bins[len(plain)].append((plain,w))
    out=[]
    for L,paths in sorted(bins.items()):
        total=sum((w for p,w in paths),F(0));best=max(w for p,w in paths);win=[p for p,w in paths if w==best];lo=min(win);hi=max(win);selected=sum((w for p,w in paths if p==lo),F(0));out.append(dict(plaintext_length=L,tokens=tokens,paths=len(paths),total_weight=total,best_path_weight=best,best_paths=len(win),best_plaintext_minimum=lo,best_plaintext_maximum=hi,unique_best_plaintext=lo==hi,selected_plaintext=lo,selected_stream_weight=selected,selected_stream_conditional_mass=selected/total))
    return out,sum(len(p) for p in bins.values())
def clean(r):return {k:v for k,v in r.items() if k!='score_scope'}
def scaled(rows):
    out=[]
    for row in rows:
        r=dict(row);L=r['plaintext_length']
        for f in ('total_weight','best_path_weight','selected_stream_weight'):r[f]/=23**L
        out.append(r)
    return out
def aggregate(rows):
    count=sum(r['paths'] for r in rows);mass=sum((r['total_weight'] for r in rows),F(0));best=max((r['best_path_weight'] for r in rows),default=None);winners=[r for r in rows if r['best_path_weight']==best];lo=min((r['best_plaintext_minimum'] for r in winners),default=None);hi=max((r['best_plaintext_maximum'] for r in winners),default=None);selected=next((r['selected_stream_weight'] for r in winners if r['selected_plaintext']==lo),F(0))
    return dict(paths=count,total_weight=mass,best_path_weight=best,best_paths=sum(r['best_paths'] for r in winners),best_plaintext_minimum=lo,best_plaintext_maximum=hi,unique_best_plaintext=bool(count) and lo==hi,selected_plaintext=lo,selected_stream_weight=selected,selected_stream_conditional_mass=selected/mass if count else None)
old=load('results/E227/v1/grid.json')+load('results/E227/v1/disabled.json');index=buckets=path_count=0
for file in sorted((O/'units').glob('*.json')):
    for row in load(file):
        z=old[index];assert row['index']==index and [r['scale'] for r in row['results']]==[[1,1],[1,23]];enabled=index<5814;rate=F(*z['rate']) if enabled else F(3,100);expected,n=oracle(Q[z['index']],z['order'],z['profile'],rate,enabled);assert [clean(r) for r in row['results'][0]['spectrum']]==serialize(expected);assert [clean(r) for r in row['results'][1]['spectrum']]==serialize(scaled(expected));a=aggregate(expected)
        for f,v in serialize(a).items():assert z['result'][f]==v
        assert z['result']['tokens']==Q[z['index']];buckets+=2*len(expected);path_count+=n;index+=1
    dump(O/'audit_progress.json',dict(queries=index,literal_buckets=buckets,positive_paths=path_count,seconds=time.perf_counter()-begin));print(load(O/'audit_progress.json'),flush=True)
    if time.perf_counter()-begin>1200:dump(O/'audit_incomplete.json',dict(queries=index,gates_not_scored=True));sys.exit(2)
assert index==7752 and path_count==103524
def long_numeric(order,name,target=None):
    n=100;dp=[{} for _ in range(n+1)];dp[0]['',0]=(1,F(1),F(1),1)
    for pos in range(n):
        for (h,L),(count,mass,best,k) in list(dp[pos].items()):
            for glyph,outputs in BOOK.items():
                if set(glyph)!={'x'} or pos+len(glyph)>n:continue
                end=pos+len(glyph)
                for plain in outputs:
                    if target is not None and not target.startswith(plain,L):continue
                    w,last=context(h,plain,order,name);w*=((F(1) if end==n else F(17,36)) if len(plain)==1 else F(19,36))
                    if end<n:w*=F(3,100)
                    state=(last,L+len(plain));c,m,s,j=dp[end].get(state,(0,F(0),None,0));score=best*w
                    if s is None or score>s:s=score;j=k
                    elif score==s:j+=k
                    dp[end][state]=(c+count,m+mass*w,s,j)
    out={}
    for L in sorted({L for h,L in dp[n]}):
        values=[v for (h,length),v in dp[n].items() if length==L];score=max(v[2] for v in values);out[L]=(sum(v[0] for v in values),sum((v[1] for v in values),F(0)),score,sum(v[3] for v in values if v[2]==score))
    return out
longs=load(O/'long.json');assert [(r['order'],r['profile']) for r in longs]==[(o,n) for o in (2,3) for n in P];long_buckets=selected_checks=0;oldlong={(r['order'],r['profile']):r['result'] for r in load('results/E227/v1/long.json') if r['length']==100};longfacts=[]
for z in longs:
    expected=long_numeric(z['order'],z['profile']);rows=z['spectrum'];assert [r['plaintext_length'] for r in rows]==list(expected)
    for r in rows:
        L=r['plaintext_length'];c,m,b,k=expected[L];assert (r['paths'],r['total_weight'],r['best_path_weight'],r['best_paths'])==(c,serialize(m),serialize(b),k);long_buckets+=1
    for i in (0,len(rows)//2,len(rows)-1):
        r=rows[i];L=r['plaintext_length'];assert len(r['selected_plaintext'])==L;c,m,b,k=long_numeric(z['order'],z['profile'],r['selected_plaintext'])[L];assert serialize(m)==r['selected_stream_weight'] and serialize(b)==r['best_path_weight'] and serialize(m/F(*r['total_weight']))==r['selected_stream_conditional_mass'];selected_checks+=1
    oldr=oldlong[z['order'],z['profile']];assert sum(r['paths'] for r in rows)==oldr['paths'];assert serialize(sum((F(*r['total_weight']) for r in rows),F(0)))==oldr['total_weight'];best=max(F(*r['best_path_weight']) for r in rows);assert serialize(best)==oldr['best_path_weight'];assert sum(r['best_paths'] for r in rows if F(*r['best_path_weight'])==best)==oldr['best_paths'];longfacts.append(dict(order=z['order'],profile=z['profile'],numeric_buckets=len(rows),selected_string_checks=3,full_independent_lex_extrema=False))
    if time.perf_counter()-begin>1200:dump(O/'audit_incomplete.json',dict(stage='long',gates_not_scored=True));sys.exit(2)
assert selected_checks==18;gates={k:True for k in ('all_short_literal_buckets','all7752_old_aggregates','fixed_length_scaling_invariance','all_long_numeric_buckets','eighteen_long_selected_checks','boundary_empty_invalid_context_fixtures')};prior=prior_checks();dump(O/'summary.json',dict(gates=gates,joint_mathematical_qualification=True,short_queries=7752,short_spectra=15504,literal_short_buckets=buckets,positive_short_paths=path_count,old_aggregate_comparisons=7752,long_spectra=6,long_numeric_buckets=long_buckets,long_selected_string_checks=selected_checks,length_information_not_inferred=True,no_source_or_native_text=True));dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=61,production_length_graph_imported=False,literal_short_buckets=buckets,positive_short_paths=path_count,long_facts=longfacts,all_long_selected_masses_or_lex_extrema_qualified=False,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(load(O/'summary.json'))
