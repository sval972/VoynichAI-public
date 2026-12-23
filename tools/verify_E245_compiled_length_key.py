from pathlib import Path
from fractions import Fraction as F
from itertools import product,permutations,combinations
from collections import Counter
from functools import lru_cache
import sys,time,subprocess
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.run_E211_context_graph import serialize
from src.statistics.length_conditioned_channel_graph import LengthConditionedChannelGraph
O=Path('results/E245/v1');reg=load('data/metadata/E245_preregistration.json');begin=time.perf_counter()
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'validation.json').exists();q=subprocess.run([sys.executable,'-m','unittest','tests.test_compiled_length_channel_key','tests.test_compiled_channel_key','tests.test_alternating_channel_key','tests.test_length_conditioned_channel_graph','tests.test_sparse_trigram_channel_graph','tests.test_trigram_channel_graph'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 125 tests' in q.stderr,(q.stdout,q.stderr)
BOOK={'x':['a','b'],'y':['c'],'xx':['aa','b'],'xy':['ac']};letters='abc';keys=list(permutations(range(3)));SCOPE='compiled key-dependent supplied-length ideal channel score; not inferred length, finite-deck likelihood or aggregated plaintext optimum'
@lru_cache(None)
def parts(text):return [()] if not text else [(p,)+tail for g,values in BOOK.items() if text.startswith(g) for p in values for tail in parts(text[len(g):])]
@lru_cache(None)
def paths(tokens,rate):
    out=[]
    for groups in product(*(parts(t) for t in tokens)):
        ps=[p for g in groups for p in g];w=F(1)
        if ps:
            for i,p in enumerate(ps):w*=((F(1) if i==len(ps)-1 else F(17,36)) if len(p)==1 else F(19,36))
            w*=rate**(len(ps)-len(tokens))*(1-rate)**(len(tokens)-1)
        if w:out.append((''.join(ps),w))
    return out
@lru_cache(None)
def weight(name,term):
    t=[letters.index(a) for a in term]
    if name=='uniform':return F(1)
    if name=='c_favored':t=[2-i for i in t]
    if len(t)==1:return (F(2),F(1),F(1,2))[t[0]]
    if len(t)==2:i,j=t;return F(((i+1)*(j+2))%7+1,8)
    i,j,k=t;return F(((i+2)*(j+3)*(k+5))%19+1,25)
def context_text(text,name,order):
    w=F(1)
    for i in range(len(text)):w*=weight(name,text[max(0,i-order+1):i+1])
    return w
def literal(old,L,key):
    records=[];mass=best=F(1);count=1;pathchecks=0
    for tokens,length in zip(old['streams'],L):
        candidates=[]
        for base,ch in paths(tuple(tokens),F(*old['rate'])):
            if len(base)!=length:continue
            text=''.join(letters[key[letters.index(a)]] for a in base);candidates.append((text,ch*context_text(text,old['profile'],old['order'])));pathchecks+=1
        n=len(candidates);total=sum((w for p,w in candidates),F(0));b=max((w for p,w in candidates),default=None);tied=[p for p,w in candidates if w==b];lo=min(tied,default=None);hi=max(tied,default=None);selected=sum((w for p,w in candidates if p==lo),F(0))
        records.append(dict(plaintext_length=length,tokens=tokens,paths=n,total_weight=total,best_path_weight=b,best_paths=len(tied),best_plaintext_minimum=lo,best_plaintext_maximum=hi,unique_best_plaintext=bool(n) and lo==hi,selected_plaintext=lo,selected_stream_weight=selected,selected_stream_conditional_mass=selected/total if n else None,score_scope=SCOPE));mass*=total;best*=b if n else 0;count*=n
    return dict(key=list(key),records=records,total_mass=mass,best_path_product=best,joint_paths=count),pathchecks
def scaled(e,L):
    out=dict(e);out['records']=[]
    for row,length in zip(e['records'],L):
        r=dict(row)
        for f in ('total_weight','best_path_weight','selected_stream_weight'):
            if r[f] is not None:r[f]/=23**length
        out['records'].append(r)
    for f in ('total_mass','best_path_product'):out[f]/=23**sum(L)
    return out
def full_search(table,key,objective):
    key=list(key);s=table[tuple(key)][objective];trace=[dict(key=list(key),score=s,pair=None,ratio=F(1) if s else None)];proposals=0
    for step in range(20):
        chosen=None;pair=None;best=s
        for a,b in combinations(range(3),2):
            k=list(key);k[a],k[b]=k[b],k[a];v=table[tuple(k)][objective];proposals+=1
            if v>best:best=v;chosen=k;pair=[a,b]
        if chosen is None:return dict(key=key,score=s,trajectory=trace,converged=True,proposals=proposals,objective=objective)
        ratio=best/s if s else None;key=chosen;s=best;trace.append(dict(key=list(key),score=s,pair=pair,ratio=ratio))
    converge=all(table[k][objective]<=s for k in keys if sum(a!=b for a,b in zip(key,k))==2)
    return dict(key=key,score=s,trajectory=trace,converged=converge,proposals=proposals,objective=objective)
def fixed_context(streams,key,name,order):return product_context([''.join(letters[key[i]] for i in s) for s in streams],name,order)
def product_context(texts,name,order):
    w=F(1)
    for text in texts:w*=context_text(text,name,order)
    return w
def alternate(table,key,name,order):
    def point(k):
        e=table[tuple(k)];s=e['best_path_product'];texts=[r['selected_plaintext'] for r in e['records']]
        if not e['joint_paths']:return dict(key=list(k),score=s,selected_plaintexts=texts,base_streams=None,context_score=None,channel_factor=None)
        inverse=[None]*3
        for i,j in enumerate(k):inverse[j]=i
        streams=[[inverse[letters.index(a)] for a in text] for text in texts];ctx=product_context(texts,name,order)
        return dict(key=list(k),score=s,selected_plaintexts=texts,base_streams=streams,context_score=ctx,channel_factor=s/ctx)
    key=list(key);p=point(key);p.update(pair=None,previous_fixed_ratio=F(1) if p['score'] else None,previous_frozen_candidate_score=None,full_score_ratio=None,reparse_gain=None);trace=[p];proposals=0
    def result(conv,reason):return dict(key=key,score=p['score'],trajectory=trace,conditional_converged=conv,stop_reason=reason,zero_unreadable=reason=='unreadable',conditional_proposals=proposals,objective='best_path_product')
    for step in range(21):
        if p['base_streams'] is None:return result(None,'unreadable')
        best=p['context_score'];pair=None;chosen=None
        for a,b in combinations(range(3),2):
            k=list(key);k[a],k[b]=k[b],k[a];score=fixed_context(p['base_streams'],k,name,order)
            if score>best:best=score;pair=[a,b];chosen=k
        proposals+=3
        if pair is None:return result(True,'conditional_optimum')
        if step==20:return result(False,'cap')
        previous=p;ratio=best/previous['context_score'];key=chosen;p=point(key);frozen=previous['score']*ratio;assert p['score']>=frozen>previous['score'];p.update(pair=pair,previous_fixed_ratio=ratio,previous_frozen_candidate_score=frozen,full_score_ratio=p['score']/previous['score'],reparse_gain=p['score']/frozen);trace.append(p)
    raise AssertionError('finite search must stop')
instances=vectors=evals=pathchecks=aggregates=scales=fulls=alts=0;counts=Counter()
for file in sorted(Path('results/E229/v1/units').glob('*.json')):
    old=load(file);z,=readgz(O/'units'/f"{old['index']:04d}.jsonl.gz");assert z['index']==old['index']==instances;Ls=list(product(*(range(2*sum(map(len,s))+2) for s in old['streams'])));assert len(Ls)==len(z['length_vectors']);aggregate={k:dict(total_mass=F(0),best_path_product=F(0),joint_paths=0) for k in keys};chosen=tuple(sum(map(len,s)) for s in old['streams']);table=None
    for L,row in zip(Ls,z['length_vectors']):
        assert row['lengths']==list(L);expected=[]
        for k,saved in zip(keys,row['evaluations']):
            e,n=literal(old,L,k);assert saved==serialize(e);expected.append(e);pathchecks+=n;evals+=1;a=aggregate[k];a['total_mass']+=e['total_mass'];a['best_path_product']=max(a['best_path_product'],e['best_path_product']);a['joint_paths']+=e['joint_paths']
        assert len(row['evaluations'])==6 and all([r['paths'] for r in e['records']]==[r['paths'] for r in expected[0]['records']] for e in expected)
        assert row['scaled_identity']==serialize(scaled(expected[0],L));scales+=1;vectors+=1
        if L==chosen:table=dict(zip(keys,expected))
    assert table is not None and z['fixed_search_lengths']==list(chosen)
    for k,previous in zip(keys,old['key_evaluations']):
        for f in ('total_mass','best_path_product'):assert aggregate[k][f]==F(*previous[f])
        assert aggregate[k]['joint_paths']==previous['joint_paths'];aggregates+=1
    for obj in ('total_mass','best_path_product'):
        for k,saved in zip(keys,z['full_searches'][obj]):
            e=full_search(table,k,obj);assert saved==serialize(e);fulls+=1;counts['full_'+obj+'_global_gaps']+=e['score']<max(v[obj] for v in table.values())
    for k,saved in zip(keys,z['alternations']):
        e=alternate(table,k,old['profile'],old['order']);assert saved==serialize(e);alts+=1;counts['alternating_global_gaps']+=e['score']<max(v['best_path_product'] for v in table.values())
        if e['conditional_converged'] is True:counts['conditional_stops_with_full_improvement']+=any(v['best_path_product']>e['score'] for kk,v in table.items() if sum(a!=b for a,b in zip(kk,e['key']))==2)
    instances+=1
    if instances%100==0:dump(O/'audit_progress.json',dict(instances=instances,length_vectors=vectors,key_evaluations=evals,literal_paths=pathchecks,seconds=time.perf_counter()-begin));print(load(O/'audit_progress.json'),flush=True)
    if time.perf_counter()-begin>600:dump(O/'audit_incomplete.json',dict(instances=instances,gates_not_scored=True));sys.exit(2)

def long_numeric(book,tokens,name,order,length,target):
    n=sum(len(t)+1 for t in tokens);nodes=[[] for _ in range(n+1)];offset=0;rate=F(3,100)
    for ti,text in enumerate(tokens):
        end=offset+len(text)
        for pos in range(len(text)):
            for glyph,plains in book.items():
                if not text.startswith(glyph,pos):continue
                dest=offset+pos+len(glyph)
                for plain in plains:
                    ch=(F(1) if dest==n-1 else F(17,36)) if len(plain)==1 else F(19,36)
                    if dest<end:ch*=rate
                    if ch:nodes[offset+pos].append((dest,plain,ch))
        ch=F(1) if ti==len(tokens)-1 else 1-rate
        if ch:nodes[end].append((end+1,'',ch))
        offset=end+1
    @lru_cache(None)
    def factor(h,p):
        w=F(1)
        for a in p:w*=weight(name,(h+a)[-order:]);h=(h+a)[-(order-1):]
        return w,h
    dp=[{} for _ in nodes];dp[0]['',0]=(1,F(1),F(1),1)
    for i in range(n):
        for (h,L),(c,m,b,k) in dp[i].items():
            for end,p,ch in nodes[i]:
                if L+len(p)>length:continue
                f,last=factor(h,p);f*=ch;state=(last,L+len(p));nc,nm,nb,nk=dp[end].get(state,(0,F(0),None,0));s=b*f
                if nb is None or s>nb:nb=s;nk=k
                elif s==nb:nk+=k
                dp[end][state]=(nc+c,nm+m*f,nb,nk)
    terminal=[v for (h,L),v in dp[n].items() if L==length];count=sum(v[0] for v in terminal);mass=sum((v[1] for v in terminal),F(0));best=max((v[2] for v in terminal),default=None);bc=sum(v[3] for v in terminal if v[2]==best);forward=[{} for _ in nodes];forward[0][0]=F(1)
    for i in range(n):
        for j,m in forward[i].items():
            for end,p,ch in nodes[i]:
                if j+len(p)<=len(target) and target.startswith(p,j):f,last=factor(target[max(0,j-order+1):j],p);endj=j+len(p);forward[end][endj]=forward[end].get(endj,F(0))+m*f*ch
    return count,mass,best,bc,forward[n].get(len(target),F(0))
longchecks=longscales=0
for z in load(O/'long.json'):
    assert z['streams']==[['x'*100]] and z['lengths']==[100];name=z['profile'];order=z['order'];u={a:weight(name,a) for a in letters};v={p:weight(name,''.join(p)) for p in product(letters,repeat=2)};t={p:weight(name,''.join(p)) for p in product(letters,repeat=3)} if order==3 else None
    for k,e in zip(keys,z['evaluations']):
        assert e['key']==list(k);r=e['records'][0];book={g:[''.join(letters[k[letters.index(a)]] for a in p) for p in vs] for g,vs in BOOK.items()};numeric=long_numeric(book,z['streams'][0],name,order,100,r['selected_plaintext']);assert numeric==(r['paths'],F(*r['total_weight']),F(*r['best_path_weight']),r['best_paths'],F(*r['selected_stream_weight']));shared=LengthConditionedChannelGraph(book,u,v,F(3,100),t).parse_length(z['streams'][0],100);assert {f:value for f,value in r.items() if f!='score_scope'}=={f:value for f,value in serialize(shared).items() if f!='score_scope'};longchecks+=1
    identity=dict(z['evaluations'][0]);identity['records']=[dict(r) for r in identity['records']]
    for r in identity['records']:
        for f in ('total_weight','best_path_weight','selected_stream_weight'):r[f]=F(*r[f])
    for f in ('total_mass','best_path_product'):identity[f]=F(*identity[f])
    assert z['scaled_identity']==serialize(scaled(identity,[100]));longscales+=1
    if time.perf_counter()-begin>600:dump(O/'long_audit_incomplete.json',dict(long_key_checks=longchecks,gates_not_scored=True));sys.exit(2)
assert (instances,aggregates,fulls,alts,longchecks,longscales)==(2070,12420,24840,12420,36,6)
primary=load(O/'execution.json');assert (primary['length_vectors'],primary['key_evaluations'],primary['full_searches'],primary['alternations'])==(vectors,evals,fulls,alts)
gates=dict(short_literal_numeric_mass_lex_exact=True,all_short_unrestricted_aggregates_exact=True,length_support_key_invariant=True,all_fixed_vector_searches_independent=True,fixed_length_scaling_exact=True,long_independent_numeric_exact=True);prior=prior_checks();s=dict(gates=gates,joint_mathematical_qualification=all(gates.values()),instances=instances,length_vectors=vectors,key_evaluations=evals,positive_literal_path_checks=pathchecks,old_unrestricted_aggregate_checks=aggregates,full_searches=fulls,independent_alternations=alts,scale_pairs=scales,long_key_numeric_checks=longchecks,long_scale_pairs=longscales,search_failure_counts=dict(counts),no_source_or_native=True,independent_full_long_lex_extrema=False,K23_performance_unqualified=True);dump(O/'summary.json',s);dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=125,new_parser_or_production_search_imported_for_expected_fields=False,short_literal_expected_records=evals,independent_conditional_and_full_searches=alts+fulls,long_independent_numeric_records=longchecks,long_shared_qualified_lex_replay=longchecks,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(s)
