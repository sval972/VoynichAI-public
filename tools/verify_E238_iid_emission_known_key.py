from pathlib import Path
from fractions import Fraction as F
from itertools import product
from collections import defaultdict
import sys,json,time,subprocess
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.run_E211_context_graph import serialize
from src.statistics.iid_emission_channel_graph import IIDEmissionChannelGraph
O=Path('results/E238/v1');reg=load('data/metadata/E238_preregistration.json');begin=time.perf_counter()
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'validation.json').exists()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_iid_code_emissions','tests.test_sparse_trigram_channel_graph','tests.test_trigram_channel_graph','tests.test_component_channel_graph','tests.test_E235_normalized_character_helpers'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 89 tests' in q.stderr,(q.stdout,q.stderr)
U=[json.loads(x) for x in Path('results/E201/v1/unigrams.jsonl').read_text(encoding='utf-8').splitlines()];B=[json.loads(x) for x in Path('results/E201/v1/bigrams.jsonl').read_text(encoding='utf-8').splitlines()]
counts={'alpha':28,'beta1':14,'beta2':11,'beta3':11,'gamma1':7,'gamma2':7};P={t:F(n,78) for t,n in counts.items()};book=defaultdict(set);emissions={};A=defaultdict(F)
for r in U:
    if r['active']:
        g,p=r['ciphertext'],r['plaintext'];book[g].add(p);emissions[g,p]=emissions.get((g,p),F(0))+P[r['code'].split('_')[1]]
for r in B:
    if r['active'] and r['v2_safe']:A[r['plaintext']]+=P[r['prefix_code'].split('_')[1]]*P[r['suffix_code'].split('_')[1]]
for r in B:
    if r['active'] and r['v2_safe']:
        g,p=r['ciphertext'],r['plaintext'];book[g].add(p);emissions[g,p]=emissions.get((g,p),F(0))+P[r['prefix_code'].split('_')[1]]*P[r['suffix_code'].split('_')[1]]/A[p]
book={g:sorted(v) for g,v in sorted(book.items())}
assert book==load('results/E237/v1/source_book.json')
assert [dict(ciphertext=g,plaintext=p,weight=serialize(v)) for (g,p),v in sorted(emissions.items())]==load('results/E237/v1/source_emissions.json')
for plain in {p for g,p in emissions}:assert sum(v for (g,p),v in emissions.items() if p==plain)==1
assert len({p for g,p in emissions})==552 and len(emissions)==18848
letters=load('results/E218/v1/letters.json');export=load('results/E221/v1/context_weights.json');W={l:{tuple(letters[i] for i in z['term']):F(*z['weight'])/23 for z in export[l]['3']} for l in ('LA','EN')};G={};rowchecks=0
for lang,w in W.items():
    for prefix in [()]+[(a,) for a in letters]+list(product(letters,repeat=2)):
        assert sum((w[prefix+(a,)] for a in letters),F(0))==1;rowchecks+=1
    start={p[0]:v for p,v in w.items() if len(p)==1};pair={p:v for p,v in w.items() if len(p)==2};tri={p:v for p,v in w.items() if len(p)==3}
    for rate in ('0','0.03'):
        for flag in (False,True):G[lang,rate,flag]=IIDEmissionChannelGraph(book,start,pair,F(rate),tri,emissions=emissions,emission_enabled=flag)

def distance(a,b):
    prev=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        row=[i]
        for j,y in enumerate(b,1):row.append(min(prev[j]+1,row[j-1]+1,prev[j-1]+(x!=y)))
        prev=row
    return prev[-1]

def literal_forward(tokens,rate,weights,targets):
    n=sum(len(t)+1 for t in tokens);nodes=[[] for _ in range(n+1)];off=0
    for ti,text in enumerate(tokens):
        end=off+len(text)
        for i in range(len(text)):
            for glyph,values in book.items():
                if not text.startswith(glyph,i):continue
                dest=off+i+len(glyph)
                for plain in values:
                    f=(F(1) if dest==n-1 else F(17,36)) if len(plain)==1 else F(19,36)
                    if dest<end:f*=rate
                    f*=emissions[glyph,plain]
                    if f:nodes[off+i].append((dest,plain,f))
        barrier=F(1) if ti==len(tokens)-1 else 1-rate
        if barrier:nodes[end].append((end+1,'',barrier))
        off=end+1
    cache={}
    def factor(h,p):
        key=(h,p)
        if key not in cache:
            v=F(1)
            for a in p:v*=weights[tuple((h+a)[-3:])];h=(h+a)[-2:]
            cache[key]=(v,h)
        return cache[key]
    dp=[{} for _ in nodes];dp[0]['']=(1,F(1),F(1),1)
    for i in range(n):
        for h,(c,m,b,k) in dp[i].items():
            for dest,p,channel in nodes[i]:
                f,last=factor(h,p);f*=channel;nc,nm,nb,nk=dp[dest].get(last,(0,F(0),None,0));score=b*f
                if nb is None or score>nb:nb=score;nk=k
                elif score==nb:nk+=k
                dp[dest][last]=(nc+c,nm+m*f,nb,nk)
    terms=list(dp[n].values());count=sum(z[0] for z in terms);mass=sum((z[1] for z in terms),F(0));best=max((z[2] for z in terms),default=None);bestcount=sum(z[3] for z in terms if z[2]==best);targetm=[]
    for target in targets:
        ds=[{} for _ in nodes];ds[0][0]=F(1)
        for i in range(n):
            for j,m in ds[i].items():
                for dest,p,channel in nodes[i]:
                    if j+len(p)<=len(target) and target.startswith(p,j):
                        f,_=factor(target[max(0,j-2):j],p);k=j+len(p);ds[dest][k]=ds[dest].get(k,F(0))+m*f*channel
        targetm.append(ds[n].get(len(target),F(0)))
    return count,mass,best,bestcount,targetm

rows=[];seen=set();forward_checks=[];disabled=0
for case in load('results/E228/v1/cases.json'):
    old={r['arm']:r for r in load(f"results/E235/v1/units/{case['ledger_index']:02d}_{case['rate']}.json")};local=[]
    for arm,model in (('MATCHING_TRIGRAM',case['language']),('OTHER_LANGUAGE_TRIGRAM','EN' if case['language']=='LA' else 'LA')):
        for flag in (False,True):
            g=G[model,case['rate'],flag];r=g.parse(case['tokens']);e,n=g.edges(case['tokens']);T=g.stream_mass(e,n,case['truth']);pred=r['selected_plaintext'];S=r['selected_stream_weight']
            assert r['paths']==old[arm]['result']['paths']
            if not flag:
                first=serialize(r);second=dict(old[arm]['result']);first.pop('score_scope');second.pop('score_scope');assert first==second and T==F(*old[arm]['known_truth_weight']);disabled+=1
            z={k:case[k] for k in ('case_id','ledger_index','language','kind','rate','message_id')};z.update(arm=arm,candidate_model=model,emission_enabled=flag,result=serialize(r),known_truth_weight=serialize(T),known_truth_retained=T>0,target_length=120,decoded_length=len(pred),edit_errors=distance(case['truth'],pred),exact=pred==case['truth'],old_edit_errors=old[arm]['edit_errors'],old_exact=old[arm]['exact'],old_selected_plaintext=old[arm]['result']['selected_plaintext'],truth_vs_selected='truth_above' if T>S else 'selected_above' if S>T else 'tie');rows.append(z);local.append(z)
            key=(case['language'],case['kind'],case['rate'])
            if flag and arm=='MATCHING_TRIGRAM' and key not in seen:
                seen.add(key);numeric=literal_forward(case['tokens'],F(case['rate']),W[model],[case['truth'],pred]);assert numeric==(r['paths'],r['total_weight'],r['best_path_weight'],r['best_paths'],[T,S]);forward_checks.append(dict(case_id=case['case_id'],emission_enabled=True,literal_emission_context_channel_numeric_and_targets_exact=True))
    assert local==load(O/'units'/f"{case['ledger_index']:02d}_{case['rate']}.json")
    dump(O/'audit_progress.json',dict(cases=len(rows)//4,outputs=len(rows),forward_cases=len(forward_checks),disabled_baselines=disabled,seconds=time.perf_counter()-begin));print(load(O/'audit_progress.json'),flush=True)
    if time.perf_counter()-begin>600:dump(O/'audit_incomplete.json',dict(outputs=len(rows),gates_not_scored=True));sys.exit(2)
ss=[]
for lang in ('LA','EN'):
    for kind in ('natural','shuffled'):
        for rate in ('0','0.03'):
            for arm in ('MATCHING_TRIGRAM','OTHER_LANGUAGE_TRIGRAM'):
                for flag in (False,True):
                    rr=[r for r in rows if(r['language'],r['kind'],r['rate'],r['arm'],r['emission_enabled'])==(lang,kind,rate,arm,flag)];assert len(rr)==4
                    ss.append(dict(language=lang,kind=kind,rate=rate,arm=arm,emission_enabled=flag,messages=4,characters=480,edit_errors=sum(r['edit_errors'] for r in rr),CER=sum(r['edit_errors'] for r in rr)/480,exact_messages=sum(r['exact'] for r in rr),old_edit_errors=sum(r['old_edit_errors'] for r in rr),old_exact_messages=sum(r['old_exact'] for r in rr),improved_messages=sum(r['edit_errors']<r['old_edit_errors'] for r in rr),regressed_messages=sum(r['edit_errors']>r['old_edit_errors'] for r in rr),wrong_above_truth=sum(r['truth_vs_selected']=='selected_above' and not r['exact'] for r in rr),decoded_lengths=[r['decoded_length'] for r in rr]))
assert ss==load(O/'strata.json')
match=[r for r in ss if(r['kind'],r['rate'],r['arm'],r['emission_enabled'])==('natural','0.03','MATCHING_TRIGRAM',True)];assert len(match)==2
gg=dict(disabled_all64_E235_graph_fields_exact=True,all_zero_exact=all(r['exact'] for r in rows if r['rate']=='0'),all_truth_retained=all(r['known_truth_retained'] for r in rows),no_worse_matching_each=all(r['edit_errors']<=r['old_edit_errors'] for r in match),strict_pooled_matching_improvement=sum(r['edit_errors'] for r in match)<sum(r['old_edit_errors'] for r in match),exact_matching_no_worse_each=all(r['exact_messages']>=r['old_exact_messages'] for r in match),source_probabilities_model_math_exact=True)
s=load(O/'summary.json');assert gg==s['gates'] and all(gg.values())==s['joint_emission_recovery_gate'];assert len(rows)==128 and disabled==64 and len(forward_checks)==8 and rowchecks==1106
prior=prior_checks();dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=89,all128_graph_fields_replayed=True,all64_disabled_E235_fields_exact=True,independent_literal_forward=forward_checks,source_emission_rows_exact=552,normalized_character_rows=1106,shared_qualified_IID_graph=True,independent_large_lex_extrema=False,metrics_strata_gates_exact=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(s)
