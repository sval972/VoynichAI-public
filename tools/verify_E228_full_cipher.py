from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict,Counter
import sys,json,time,subprocess
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.run_E211_context_graph import serialize
from tools.E228_full_cipher_helpers import CachedTrigramChannelGraph
from src.statistics.stream_mass_certificates import classify
O=Path('results/E228/v1');reg=load('data/metadata/E228_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'validation.json').exists();begin=time.perf_counter()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_E228_full_cipher_helpers','tests.test_trigram_channel_graph','tests.test_component_channel_graph','tests.test_stream_mass_certificates'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 66 tests' in q.stderr,(q.stdout,q.stderr)
# Rebuild literal codebook and mapped scores without production helper factories.
book=defaultdict(set)
for file,isbigram in (('results/E201/v1/unigrams.jsonl',False),('results/E201/v1/bigrams.jsonl',True)):
    for line in Path(file).read_text(encoding='utf-8').splitlines():
        z=json.loads(line)
        if z['active'] and (not isbigram or z['v2_safe']):book[z['ciphertext']].add(z['plaintext'])
book={k:sorted(v) for k,v in sorted(book.items())};letters=load('results/E218/v1/letters.json');export=load('results/E221/v1/context_weights.json');weights={l:{tuple(letters[i] for i in z['term']):F(*z['weight']) for z in export[l]['3']} for l in ('LA','EN')};graphs={}
for lang,w in weights.items():
    start={p[0]:v for p,v in w.items() if len(p)==1};pair={p:v for p,v in w.items() if len(p)==2};triple={p:v for p,v in w.items() if len(p)==3}
    for rate in ('0','0.03'):graphs[lang,rate]=CachedTrigramChannelGraph(book,start,pair,F(0) if rate=='0' else F(3,100),triple)

def distance(a,b):
    prev=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        row=[i]
        for j,y in enumerate(b,1):row.append(min(prev[j]+1,row[j-1]+1,prev[j-1]+(x!=y)))
        prev=row
    return prev[-1]

literal_by=defaultdict(list)
for glyph,values in book.items():literal_by[glyph[0]].append((glyph,values))
def independent_forward(tokens,rate,lang,targets):
    n=sum(len(t)+1 for t in tokens);nodes=[[] for _ in range(n+1)];off=0;w=weights[lang]
    for ti,t in enumerate(tokens):
        end=off+len(t)
        for i in range(len(t)):
            for glyph,values in literal_by[t[i]]:
                if not t.startswith(glyph,i):continue
                dest=off+i+len(glyph)
                for plain in values:
                    channel=((F(1) if dest==n-1 else F(17,36)) if len(plain)==1 else F(19,36))
                    if dest<end:channel*=rate
                    if channel:nodes[off+i].append((dest,plain,channel))
        nodes[end].append((end+1,'',F(1) if ti==len(tokens)-1 else 1-rate));off=end+1
    cache={}
    def factor(history,plain,channel):
        key=(history,plain)
        if key not in cache:
            f=F(1);h=history
            for a in plain:f*=w[tuple((h+a)[-3:])];h=(h+a)[-2:]
            cache[key]=(f,h)
        f,h=cache[key];return f*channel,h
    dp=[{} for _ in nodes];dp[0]['']=(1,F(1),F(1),1)
    for i in range(n):
        for history,(count,mass,best,k) in dp[i].items():
            for dest,plain,channel in nodes[i]:
                f,last=factor(history,plain,channel);score=best*f;c,m,s,bk=dp[dest].get(last,(0,F(0),None,0))
                if s is None or score>s:s=score;bk=k
                elif score==s:bk+=k
                dp[dest][last]=(c+count,m+mass*f,s,bk)
    terms=list(dp[n].values());count=sum(z[0] for z in terms);mass=sum((z[1] for z in terms),F(0));best=max((z[2] for z in terms),default=None);bestcount=sum(z[3] for z in terms if z[2]==best);targetmass=[]
    for target in targets:
        d=[{} for _ in nodes];d[0][0]=F(1)
        for i in range(n):
            for j,m in d[i].items():
                for dest,plain,channel in nodes[i]:
                    if target.startswith(plain,j) and j+len(plain)<=len(target):
                        f,_=factor(target[max(0,j-2):j],plain,channel);k=j+len(plain);d[dest][k]=d[dest].get(k,F(0))+m*f
        targetmass.append(d[n].get(len(target),F(0)))
    return count,mass,best,bestcount,targetmass

ledger=load('results/E218/v1/audit_only_truth.json');cases=load(O/'cases.json');expectedcases=[]
for i,z in enumerate(ledger):
    for rate,offset in (('0',0),('0.03',1)):
        unit=z['source_unit']+offset;file=f'results/E216/v1/units/{unit:04d}.json';old=load(file);base={r['arm']:r for r in old}
        for r in old:assert(r['message_id'],r['language'],r['kind'],r['version'],r['rate'])==(z['message_id'],z['language'],z['kind'],'v2',rate)
        expectedcases.append(dict(case_id=f'{i:02d}_{rate}',ledger_index=i,source_unit=unit,message_index=old[0]['message_index'],message_id=z['message_id'],language=z['language'],kind=z['kind'],rate=rate,tokens=old[0]['result']['tokens'],truth=z['literal_truth'],baseline_matching=base['MATCHING_BIGRAM'],baseline_other=base['OTHER_LANGUAGE_BIGRAM'],source_sha256=sha(file)))
assert cases==expectedcases;rows=[];seen=set();forward=[]
for case in cases:
    local=[]
    for arm,model,baseline in (('MATCHING_TRIGRAM',case['language'],case['baseline_matching']),('OTHER_LANGUAGE_TRIGRAM','EN' if case['language']=='LA' else 'LA',case['baseline_other'])):
        graph=graphs[model,case['rate']];r=graph.parse(case['tokens']);edges,n=graph.edges(case['tokens']);T=graph.stream_mass(edges,n,case['truth']);pred=r['selected_plaintext'];plain=pred or ''
        cert=classify(r['total_weight'],T,r['selected_stream_weight'],r['best_path_weight'],pred==case['truth']) if T and r['paths'] else dict(category='truth_missing',truth_unique_mass_maximizer_certified=False)
        z={k:case[k] for k in ('case_id','ledger_index','source_unit','message_index','message_id','language','kind','rate')};z.update(arm=arm,candidate_model=model,result=serialize(r),known_truth_weight=serialize(T),known_truth_conditional_mass=serialize(T/r['total_weight']) if r['paths'] else None,target_length=120,decoded_length=len(plain),edit_errors=distance(case['truth'],plain),exact=pred==case['truth'],known_truth_retained=T>0,mass_certificate=cert,old_bigram_edit_errors=baseline['edit_errors'],old_bigram_exact=baseline['exact']);local.append(z);rows.append(z)
        key=(case['language'],case['kind'],case['rate'])
        if arm=='MATCHING_TRIGRAM' and key not in seen:
            seen.add(key);c,m,b,k,tm=independent_forward(case['tokens'],graph.rate,model,[case['truth'],plain]);assert(c,m,b,k,tm)==(r['paths'],r['total_weight'],r['best_path_weight'],r['best_paths'],[T,r['selected_stream_weight']]);forward.append(dict(case_id=case['case_id'],literal_catalog_numeric_and_truth_selected_mass_exact=True))
    assert local==load(O/'units'/f"{case['ledger_index']:02d}_{case['rate']}.json")
    dump(O/'audit_progress.json',dict(cases=len(rows)//2,outputs=len(rows),independent_forward=len(forward),seconds=time.perf_counter()-begin));print(load(O/'audit_progress.json'),flush=True)
    if time.perf_counter()-begin>3600:dump(O/'audit_incomplete.json',dict(outputs=len(rows),gates_not_scored=True));sys.exit(2)
assert len(rows)==64 and len(forward)==8;ss=[]
for lang in ('LA','EN'):
    for kind in ('natural','shuffled'):
        for rate in ('0','0.03'):
            for arm in ('MATCHING_TRIGRAM','OTHER_LANGUAGE_TRIGRAM'):
                rr=[z for z in rows if(z['language'],z['kind'],z['rate'],z['arm'])==(lang,kind,rate,arm)];assert len(rr)==4
                ss.append(dict(language=lang,kind=kind,rate=rate,arm=arm,messages=4,target_characters=480,edit_errors=sum(z['edit_errors'] for z in rr),CER=sum(z['edit_errors'] for z in rr)/480,exact_messages=sum(z['exact'] for z in rr),old_bigram_edit_errors=sum(z['old_bigram_edit_errors'] for z in rr),old_bigram_exact_messages=sum(z['old_bigram_exact'] for z in rr),known_truth_missing=sum(not z['known_truth_retained'] for z in rr),mass_categories=dict(Counter(z['mass_certificate']['category'] for z in rr))))
assert ss==load(O/'strata.json')
def get(l,a):return next(z for z in ss if(z['language'],z['kind'],z['rate'],z['arm'])==(l,'natural','0.03',a))
gg=dict(all_zero_exact=all(z['exact'] for z in rows if z['rate']=='0'),all_truth_retained=all(z['known_truth_retained'] for z in rows),matching_three_percent_each=all(get(l,'MATCHING_TRIGRAM')['CER']<=.03 for l in ('LA','EN')),matching_no_worse_bigram_each=all(get(l,'MATCHING_TRIGRAM')['edit_errors']<=get(l,'MATCHING_TRIGRAM')['old_bigram_edit_errors'] for l in ('LA','EN')),matching_better_other_each=all(get(l,'MATCHING_TRIGRAM')['CER']<get(l,'OTHER_LANGUAGE_TRIGRAM')['CER'] for l in ('LA','EN')),one_exact_loss_each=all(get(l,'MATCHING_TRIGRAM')['exact_messages']>=1 for l in ('LA','EN')))
s=load(O/'summary.json');assert gg==s['gates'] and all(gg.values())==s['joint_full_cipher_gate']
prior=prior_checks();dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=66,source_case_book_model_reconstruction_exact=True,all_graph_fields_replayed=64,shared_qualified_cached_graph_replay=True,independent_literal_forward_cases=forward,independent_edit_metrics_strata_gates=True,independent_large_lex_extrema=False,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(s)
