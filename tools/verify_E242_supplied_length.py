from pathlib import Path
from fractions import Fraction as F
from itertools import product
from collections import defaultdict
import sys,json,time,subprocess
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.run_E211_context_graph import serialize
from src.statistics.length_conditioned_channel_graph import LengthConditionedChannelGraph
O=Path('results/E242/v1');reg=load('data/metadata/E242_preregistration.json');begin=time.perf_counter()
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'validation.json').exists();q=subprocess.run([sys.executable,'-m','unittest','tests.test_E242_supplied_length_helpers','tests.test_length_conditioned_channel_graph','tests.test_sparse_trigram_channel_graph','tests.test_trigram_channel_graph'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 73 tests' in q.stderr,(q.stdout,q.stderr)
book=defaultdict(set)
for filename,bigram in (('results/E201/v1/unigrams.jsonl',False),('results/E201/v1/bigrams.jsonl',True)):
    for line in Path(filename).read_text(encoding='utf-8').splitlines():
        z=json.loads(line)
        if z['active'] and (not bigram or z['v2_safe']):book[z['ciphertext']].add(z['plaintext'])
book={g:sorted(p) for g,p in sorted(book.items())};letters=load('results/E218/v1/letters.json');export=load('results/E221/v1/context_weights.json');W={l:{tuple(letters[i] for i in z['term']):F(*z['weight']) for z in export[l]['3']} for l in ('LA','EN')};normal={l:{p:w/23 for p,w in weights.items()} for l,weights in W.items()};G={};rowchecks=0
for model,weights in W.items():
    for prefix in [()]+[(a,) for a in letters]+list(product(letters,repeat=2)):assert sum((normal[model][prefix+(a,)] for a in letters),F(0))==1;rowchecks+=1
    for normalized in (True,False):
        weights=normal[model] if normalized else W[model];start={p[0]:w for p,w in weights.items() if len(p)==1};pair={p:w for p,w in weights.items() if len(p)==2};tri={p:w for p,w in weights.items() if len(p)==3}
        for rate in ('0','0.03'):G[model,rate,normalized]=LengthConditionedChannelGraph(book,start,pair,F(rate),tri)
def distance(a,b):
    row=list(range(len(b)+1))
    for i,a0 in enumerate(a,1):
        new=[i]
        for j,b0 in enumerate(b,1):new.append(min(row[j]+1,new[j-1]+1,row[j-1]+(a0!=b0)))
        row=new
    return row[-1]
def literal_forward_length(tokens,rate,weights,targets,length):
    n=sum(len(t)+1 for t in tokens);nodes=[[] for _ in range(n+1)];offset=0
    for ti,text in enumerate(tokens):
        end=offset+len(text)
        for pos in range(len(text)):
            for glyph,values in book.items():
                if not text.startswith(glyph,pos):continue
                dest=offset+pos+len(glyph)
                for plain in values:
                    w=(F(1) if dest==n-1 else F(17,36)) if len(plain)==1 else F(19,36)
                    if dest<end:w*=rate
                    if w:nodes[offset+pos].append((dest,plain,w))
        barrier=F(1) if ti==len(tokens)-1 else 1-rate
        if barrier:nodes[end].append((end+1,'',barrier))
        offset=end+1
    cache={}
    def factor(h,p):
        k=(h,p)
        if k not in cache:
            w=F(1)
            for a in p:w*=weights[tuple((h+a)[-3:])];h=(h+a)[-2:]
            cache[k]=(w,h)
        return cache[k]
    dp=[{} for _ in nodes];dp[0]['',0]=(1,F(1),F(1),1)
    for i in range(n):
        for (h,L),(c,m,b,k) in dp[i].items():
            for dest,p,channel in nodes[i]:
                if L+len(p)>length:continue
                f,last=factor(h,p);f*=channel;state=(last,L+len(p));nc,nm,nb,nk=dp[dest].get(state,(0,F(0),None,0));score=b*f
                if nb is None or score>nb:nb=score;nk=k
                elif score==nb:nk+=k
                dp[dest][state]=(nc+c,nm+m*f,nb,nk)
    terminal=[v for (h,L),v in dp[n].items() if L==length];count=sum(v[0] for v in terminal);mass=sum((v[1] for v in terminal),F(0));best=max((v[2] for v in terminal),default=None);bestcount=sum(v[3] for v in terminal if v[2]==best);target_mass=[]
    for target in targets:
        assert len(target)==length;ds=[{} for _ in nodes];ds[0][0]=F(1)
        for i in range(n):
            for j,m in ds[i].items():
                for dest,p,channel in nodes[i]:
                    if j+len(p)<=length and target.startswith(p,j):f,_=factor(target[max(0,j-2):j],p);k=j+len(p);ds[dest][k]=ds[dest].get(k,F(0))+m*f*channel
        target_mass.append(ds[n].get(length,F(0)))
    return count,mass,best,bestcount,target_mass
rows=[];forward=[];scalings=0
for case in load('results/E228/v1/cases.json'):
    assert len(case['truth'])==120;old={r['arm']:r for r in load(f"results/E235/v1/units/{case['ledger_index']:02d}_{case['rate']}.json")};local=[]
    for arm,model in (('MATCHING_TRIGRAM',case['language']),('OTHER_LANGUAGE_TRIGRAM','EN' if case['language']=='LA' else 'LA')):
        paired=[]
        for normalized in (True,False):
            g=G[model,case['rate'],normalized];r=g.parse_length(case['tokens'],120);edges,n=g.edges(case['tokens']);T=g.stream_mass(edges,n,case['truth']);pred=r['selected_plaintext'];S=r['selected_stream_weight'];z={k:case[k] for k in ('case_id','ledger_index','language','kind','rate','message_id')};z.update(arm=arm,candidate_model=model,normalized=normalized,result=serialize(r),known_truth_weight=serialize(T),known_truth_retained=T>0,supplied_length=120,decoded_length=len(pred or ''),edit_errors=distance(case['truth'],pred or ''),exact=pred==case['truth'],old_edit_errors=old[arm]['edit_errors'],old_exact=old[arm]['exact'],old_selected_plaintext=old[arm]['result']['selected_plaintext'],truth_vs_selected='truth_above' if T>S else 'selected_above' if S>T else 'tie');paired.append((r,T,S));local.append(z);rows.append(z)
            if normalized:
                assert pred is not None;numeric=literal_forward_length(case['tokens'],F(case['rate']),normal[model],[case['truth'],pred],120);assert numeric==(r['paths'],r['total_weight'],r['best_path_weight'],r['best_paths'],[T,S]);forward.append(dict(case_id=case['case_id'],arm=arm,all_length_numeric_and_target_masses_exact=True))
        norm,T,S=paired[0];raw,rawT,rawS=paired[1];expected=dict(raw)
        for f in ('total_weight','best_path_weight','selected_stream_weight'):expected[f]/=23**120
        assert expected==norm and T==rawT/23**120 and S==rawS/23**120;scalings+=1
    assert local==load(O/'units'/f"{case['ledger_index']:02d}_{case['rate']}.json");dump(O/'audit_progress.json',dict(cases=len(rows)//4,outputs=len(rows),independent_length_forward=len(forward),seconds=time.perf_counter()-begin));print(load(O/'audit_progress.json'),flush=True)
    if time.perf_counter()-begin>1200:dump(O/'audit_incomplete.json',dict(outputs=len(rows),gates_not_scored=True));sys.exit(2)
groups=[]
for lang in ('LA','EN'):
    for kind in ('natural','shuffled'):
        for rate in ('0','0.03'):
            for arm in ('MATCHING_TRIGRAM','OTHER_LANGUAGE_TRIGRAM'):
                rr=[r for r in rows if r['normalized'] and(r['language'],r['kind'],r['rate'],r['arm'])==(lang,kind,rate,arm)];assert len(rr)==4;groups.append(dict(language=lang,kind=kind,rate=rate,arm=arm,messages=4,characters=480,edit_errors=sum(r['edit_errors'] for r in rr),exact_messages=sum(r['exact'] for r in rr),old_edit_errors=sum(r['old_edit_errors'] for r in rr),old_exact_messages=sum(r['old_exact'] for r in rr),improved_messages=sum(r['edit_errors']<r['old_edit_errors'] for r in rr),regressed_messages=sum(r['edit_errors']>r['old_edit_errors'] for r in rr)))
assert groups==load(O/'strata.json');matching=[g for g in groups if(g['kind'],g['rate'],g['arm'])==('natural','0.03','MATCHING_TRIGRAM')];assert len(matching)==2;gg=dict(all_zero_exact=all(r['exact'] for r in rows if r['rate']=='0'),all_truth_retained=all(r['known_truth_retained'] for r in rows),all_supplied_lengths_respected=all(r['decoded_length']==120 for r in rows),matching_no_worse_each=all(g['edit_errors']<=g['old_edit_errors'] for g in matching),strict_pooled_matching_improvement=sum(g['edit_errors'] for g in matching)<2,all_eight_natural_matching_exact=sum(g['exact_messages'] for g in matching)==8,matching_exact_count_no_worse_each=all(g['exact_messages']>=g['old_exact_messages'] for g in matching));summary=load(O/'summary.json');assert summary['gates']==gg and summary['supplied_length_recovery_gate']==all(gg.values());assert len(rows)==128 and len(forward)==64 and rowchecks==1106 and scalings==64;prior=prior_checks();dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=73,graph_replays=128,independent_literal_length_forward_cases=64,independent_forward=forward,weight_scale_bucket_pairs_exact=64,normalized_rows=1106,source_and_baseline_fields_exact=True,metrics_strata_gates_exact=True,shared_qualified_large_lex_replay=True,independent_large_lex_extrema=False,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(summary)
