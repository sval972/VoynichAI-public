from pathlib import Path
from fractions import Fraction as F
from itertools import product
from collections import defaultdict
import sys,json,time,subprocess
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.run_E211_context_graph import serialize
from src.statistics.sparse_trigram_channel_graph import SparseTrigramChannelGraph
O=Path('results/E235/v1');reg=load('data/metadata/E235_preregistration.json');begin=time.perf_counter()
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'validation.json').exists()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_E235_normalized_character_helpers','tests.test_sparse_trigram_channel_graph','tests.test_trigram_channel_graph','tests.test_component_channel_graph'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 73 tests' in q.stderr,(q.stdout,q.stderr)
book=defaultdict(set)
for file,bigram in (('results/E201/v1/unigrams.jsonl',False),('results/E201/v1/bigrams.jsonl',True)):
    for line in Path(file).read_text(encoding='utf-8').splitlines():
        z=json.loads(line)
        if z['active'] and (not bigram or z['v2_safe']):book[z['ciphertext']].add(z['plaintext'])
book={k:sorted(v) for k,v in sorted(book.items())};letters=load('results/E218/v1/letters.json');export=load('results/E221/v1/context_weights.json');W={l:{tuple(letters[i] for i in z['term']):F(*z['weight']) for z in export[l]['3']} for l in ('LA','EN')};G={};normal={};rowchecks=0
for lang,w in W.items():
    normal[lang]={k:v/F(23) for k,v in w.items()}
    for prefix in [()]+[(a,) for a in letters]+list(product(letters,repeat=2)):
        assert sum((normal[lang][prefix+(a,)] for a in letters),F(0))==1;rowchecks+=1
    for scale in (F(1),F(1,23)):
        start={k[0]:v*scale for k,v in w.items() if len(k)==1};pair={k:v*scale for k,v in w.items() if len(k)==2};tri={k:v*scale for k,v in w.items() if len(k)==3}
        for rate in ('0','0.03'):G[lang,rate,scale]=SparseTrigramChannelGraph(book,start,pair,F(rate),tri)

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

rows=[];seen=set();forward=[];scaling=0
for case in load('results/E228/v1/cases.json'):
    old={r['arm']:r for r in load(f"results/E228/v1/units/{case['ledger_index']:02d}_{case['rate']}.json")};local=[]
    for arm,model in (('MATCHING_TRIGRAM',case['language']),('OTHER_LANGUAGE_TRIGRAM','EN' if case['language']=='LA' else 'LA')):
        g=G[model,case['rate'],F(1,23)];r=g.parse(case['tokens']);e,n=g.edges(case['tokens']);T=g.stream_mass(e,n,case['truth']);pred=r['selected_plaintext'];S=r['selected_stream_weight'];oldg=G[model,case['rate'],F(1)];oe,on=oldg.edges(case['tokens'])
        assert e==oe and n==on and r['paths']==old[arm]['result']['paths']
        assert T==F(*old[arm]['known_truth_weight'])/F(23)**120
        assert S==oldg.stream_mass(oe,on,pred)/F(23)**len(pred);scaling+=2
        z={k:case[k] for k in ('case_id','ledger_index','language','kind','rate','message_id')};z.update(arm=arm,candidate_model=model,result=serialize(r),known_truth_weight=serialize(T),known_truth_retained=T>0,target_length=120,decoded_length=len(pred),edit_errors=distance(case['truth'],pred),exact=pred==case['truth'],old_edit_errors=old[arm]['edit_errors'],old_exact=old[arm]['exact'],old_selected_plaintext=old[arm]['result']['selected_plaintext'],truth_vs_selected='truth_above' if T>S else 'selected_above' if S>T else 'tie');local.append(z);rows.append(z)
        key=(case['language'],case['kind'],case['rate'])
        if arm=='MATCHING_TRIGRAM' and key not in seen:
            seen.add(key);values=literal_forward(case['tokens'],F(case['rate']),normal[model],[case['truth'],pred]);assert values==(r['paths'],r['total_weight'],r['best_path_weight'],r['best_paths'],[T,S]);forward.append(dict(case_id=case['case_id'],all_numeric_and_target_masses_exact=True))
    assert local==load(O/'units'/f"{case['ledger_index']:02d}_{case['rate']}.json")
    dump(O/'audit_progress.json',dict(cases=len(rows)//2,outputs=len(rows),forward_cases=len(forward),seconds=time.perf_counter()-begin));print(load(O/'audit_progress.json'),flush=True)
    if time.perf_counter()-begin>600:dump(O/'audit_incomplete.json',dict(outputs=len(rows),gates_not_scored=True));sys.exit(2)
ss=[]
for lang in ('LA','EN'):
    for kind in ('natural','shuffled'):
        for rate in ('0','0.03'):
            for arm in ('MATCHING_TRIGRAM','OTHER_LANGUAGE_TRIGRAM'):
                rr=[r for r in rows if(r['language'],r['kind'],r['rate'],r['arm'])==(lang,kind,rate,arm)];assert len(rr)==4
                ss.append(dict(language=lang,kind=kind,rate=rate,arm=arm,messages=4,characters=480,edit_errors=sum(r['edit_errors'] for r in rr),CER=sum(r['edit_errors'] for r in rr)/480,exact_messages=sum(r['exact'] for r in rr),old_edit_errors=sum(r['old_edit_errors'] for r in rr),old_exact_messages=sum(r['old_exact'] for r in rr),improved_messages=sum(r['edit_errors']<r['old_edit_errors'] for r in rr),regressed_messages=sum(r['edit_errors']>r['old_edit_errors'] for r in rr),wrong_above_truth=sum(r['truth_vs_selected']=='selected_above' and not r['exact'] for r in rr),decoded_lengths=[r['decoded_length'] for r in rr]))
assert ss==load(O/'strata.json')
def get(l,a):return next(g for g in ss if(g['language'],g['kind'],g['rate'],g['arm'])==(l,'natural','0.03',a))
match=[get(l,'MATCHING_TRIGRAM') for l in ('LA','EN')]
gg=dict(all_zero_exact=all(r['exact'] for r in rows if r['rate']=='0'),all_truth_retained=all(r['known_truth_retained'] for r in rows),no_worse_matching_each=all(g['edit_errors']<=g['old_edit_errors'] for g in match),strict_pooled_matching_improvement=sum(g['edit_errors'] for g in match)<sum(g['old_edit_errors'] for g in match),exact_messages_no_worse_each=all(g['exact_messages']>=g['old_exact_messages'] for g in match),matching_better_other_each=all(get(l,'MATCHING_TRIGRAM')['edit_errors']<get(l,'OTHER_LANGUAGE_TRIGRAM')['edit_errors'] for l in ('LA','EN')))
s=load(O/'summary.json');assert gg==s['gates'] and all(gg.values())==s['joint_recovery_gate']
assert len(rows)==64 and len(forward)==8 and scaling==128 and rowchecks==1106
prior=prior_checks();dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=73,graph_replays=64,independent_forward=forward,exact_scaling_certificates=128,normalized_rows=1106,shared_qualified_graph=True,independent_large_lex_extrema=False,metrics_strata_gates_exact=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(s)
