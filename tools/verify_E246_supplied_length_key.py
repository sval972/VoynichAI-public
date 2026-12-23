from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict,Counter
from itertools import combinations
from math import factorial
import sys,time,json,subprocess
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.run_E211_context_graph import serialize
from tools.E244_literal_forward_oracle import numeric,literal_edges
from src.statistics.compiled_length_channel_key import CompiledLengthChannelKey
from src.statistics.alternating_channel_key import search
from src.statistics.sparse_trigram_channel_graph import SparseTrigramChannelGraph
from src.statistics.length_conditioned_channel_graph import LengthConditionedChannelGraph
O=Path('results/E246/v1');reg=load('data/metadata/E246_preregistration.json');begin=time.perf_counter()
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'validation.json').exists();q=subprocess.run([sys.executable,'-m','unittest','tests.test_E246_supplied_length_key_helpers','tests.test_E244_literal_forward_oracle','tests.test_compiled_length_channel_key','tests.test_compiled_channel_key','tests.test_alternating_channel_key','tests.test_length_conditioned_channel_graph','tests.test_sparse_trigram_channel_graph','tests.test_trigram_channel_graph'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 145 tests' in q.stderr,(q.stdout,q.stderr)
letters=load('results/E218/v1/letters.json');rank={a:i for i,a in enumerate(letters)};catalog=defaultdict(set)
for filename,binary in (('results/E201/v1/unigrams.jsonl',False),('results/E201/v1/bigrams.jsonl',True)):
    for line in Path(filename).read_text(encoding='utf-8').splitlines():
        r=json.loads(line)
        if r['active'] and(not binary or r['v2_safe']):catalog[r['ciphertext']].add(r['plaintext'])
catalog={g:sorted(ps) for g,ps in catalog.items()};oldreq=load('results/E236/v1/requests.json');oldtruth=load('results/E236/v1/audit_only_truth.json');oldcommon=load('results/E236/v1/common_random_starts.json');indices=[]
for lang in ('LA','EN'):
    i=next(i for i,tr in enumerate(oldtruth) if(tr['language'],tr['kind'],tr['rate'])==(lang,'natural','0.03'));assert i==(0 if lang=='LA' else 2);j=next(j for j,tr in enumerate(oldtruth) if tr['source_request_id']==oldtruth[i]['source_request_id'] and tr['rate']=='0');indices.extend((i,j))
indices.sort();requests=load(O/'requests.json');ledger=load(O/'audit_only_truth.json');common=load(O/'common_random_starts.json');assert requests==[dict(oldreq[i],lengths=[120]*4) for i in indices] and ledger==[dict(original_request_index=i,truth=oldtruth[i]) for i in indices] and common=={oldreq[i]['request_id']:oldcommon[oldreq[i]['request_id']] for i in indices}
for r,tr in zip(requests,ledger):
    perm=tr['truth']['plaintext_to_symbol'];basis={g:sorted(''.join(letters[perm[rank[a]]] for a in p) for p in ps) for g,ps in catalog.items()};assert r['book']==basis and all(len(s)==120 for s in tr['truth']['truth_streams'])
export=load('results/E221/v1/context_weights.json');fit=load('results/E212/v2/context_counts.json');W={m:{tuple(letters[i] for i in z['term']):F(*z['weight'])/23 for z in export[m]['3']} for m in ('LA','EN')}
def context(streams,key,w):
    total=F(1)
    for s in streams:
        text=[letters[key[i]] for i in s]
        for j in range(len(text)):total*=w[tuple(text[max(0,j-2):j+1])]
    return total
def distance(a,b):
    row=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        new=[i]
        for j,y in enumerate(b,1):new.append(min(row[j]+1,new[j-1]+1,row[j-1]+(x!=y)))
        row=new
    return row[-1]
def support(book,streams,rate):
    found=set()
    for tokens in streams:
        nodes,n=literal_edges(book,tokens,rate);reach=[set() for _ in nodes];reach[0].add(0)
        for i in range(n):
            for L in reach[i]:
                for end,p,ch in nodes[i]:
                    if L+len(p)<=120:reach[end].add(L+len(p))
        live=[set() for _ in nodes];live[n].add(120)
        for i in range(n-1,-1,-1):
            for L in reach[i]:
                for end,p,ch in nodes[i]:
                    if L+len(p) in live[end]:live[i].add(L);found.update(rank[a] for a in p)
    return sorted(found)
def reference(request,key,model,independent_numeric=False):
    book={g:[''.join(letters[key[rank[a]]] for a in p) for p in ps] for g,ps in request['book'].items()};w=W[model];g=LengthConditionedChannelGraph(book,{p[0]:v for p,v in w.items() if len(p)==1},{p:v for p,v in w.items() if len(p)==2},F(request['rate']),{p:v for p,v in w.items() if len(p)==3});records=[g.parse_length(tokens,120) for tokens in request['streams']];score=F(1)
    for tokens,row in zip(request['streams'],records):
        score*=row['best_path_weight'] if row['paths'] else 0
        if independent_numeric:
            check=numeric(book,tokens,F(request['rate']),w,[row['selected_plaintext']],120);assert check==(row['paths'],row['total_weight'],row['best_path_weight'],row['best_paths'],[row['selected_stream_weight']])
    return score,records
def fields(records):return [{k:v for k,v in r.items() if k not in ('plaintext_length','score_scope')} for r in records]
rows=[];modelrows=[];trials_checked=points=neighbors=zero_trials=full_candidates=numeric_records=0;subset=[]
baseline_recovery={r['request_id']:r for r in load('results/E236/v1/recovery_rows.json')}
for i,(r,entry) in enumerate(zip(requests,ledger)):
    tr=entry['truth'];oldindex=entry['original_request_index'];old=load(f'results/E236/v1/searches/{oldindex:02d}.json')['result'];s=load(O/f'searches/{i:02d}.json')['result'];assert s['request_id']==r['request_id'] and s['supplied_lengths']==[120]*4;u={a:F(1) for a in letters};pair={(a,b):F(1) for a in letters for b in letters};first=SparseTrigramChannelGraph(r['book'],u,pair,F(r['rate'])).parse(r['streams'][0])['selected_plaintext'];assert s['uniform_first_base_reading']==first==old['uniform_first_base_reading'];ps=support(r['book'],r['streams'],F(r['rate']));assert s['possible_basis_symbols']==ps;arms={}
    for model in ('LA','EN'):
        w=W[model];g=CompiledLengthChannelKey(r['book'],{p[0]:v for p,v in w.items() if len(p)==1},{p:v for p,v in w.items() if len(p)==2},F(r['rate']),r['streams'],[120]*4,{p:v for p,v in w.items() if len(p)==3});counts=Counter(first);a=sorted(range(23),key=lambda j:(-counts[letters[j]],j));b=sorted(range(23),key=lambda j:(-fit[model]['unigrams'][letters[j]],j));freq=[None]*23
        for aa,bb in zip(a,b):freq[aa]=bb
        starts=[freq]+common[r['request_id']];saved=s['candidate_models'][model];assert starts==saved['initial_keys']==old['candidate_models'][model]['initial_keys'];trials=[search(g,k,100) for k in starts];assert serialize(trials)==saved['restarts'];trials_checked+=4
        if r['rate']=='0':assert serialize(trials)==old['candidate_models'][model]['restarts'];zero_trials+=4
        for t in trials:
            previous=None
            for p in t['trajectory']:
                assert all(len(text)==120 for text in p['selected_plaintexts']);k=p['key'];inverse=[None]*23
                for aa,bb in enumerate(k):inverse[bb]=aa
                streams=[[inverse[rank[a]] for a in text] for text in p['selected_plaintexts']];score=context(streams,k,w);assert streams==p['base_streams'] and score==p['context_score'] and p['score']==score*p['channel_factor']
                if previous is not None:
                    aa,bb=p['pair'];new=list(previous['key']);new[aa],new[bb]=new[bb],new[aa];assert new==k;frozen=context(previous['base_streams'],k,w)*previous['channel_factor'];assert frozen==p['previous_frozen_candidate_score'] and frozen/previous['score']==p['previous_fixed_ratio'] and p['score']>=frozen>previous['score'] and p['score']/frozen==p['reparse_gain']
                previous=p;points+=1
            improving=0
            for aa,bb in combinations(range(23),2):
                k=list(t['key']);k[aa],k[bb]=k[bb],k[aa];improving+=context(previous['base_streams'],k,w)>previous['context_score'];neighbors+=1
            assert t['conditional_converged']==(improving==0)
        best=max(t['score'] for t in trials);chosen=min((j for j,t in enumerate(trials) if t['score']==best),key=lambda j:(tuple(trials[j]['key']),j));k=trials[chosen]['key'];e=g.evaluate(k,cache=False);expected=dict(initial_keys=starts,restarts=trials,chosen_restart=chosen,selected_key=k,selected_score=best,selected_records=e['records'],all_conditional_converged=all(t['conditional_converged'] is True for t in trials),conditional_proposals=sum(t['conditional_proposals'] for t in trials));assert serialize(expected)==saved;arms[model]=expected
        if r['rate']=='0':
            before=old['candidate_models'][model];assert (k,chosen,serialize(best))==(before['selected_key'],before['chosen_restart'],before['selected_score']) and serialize(fields(e['records']))==fields(before['selected_records'])
        truth_score=None;known_exact=None
        if model==tr['language']:
            check,recs=reference(r,k,model,True);assert check==best and serialize(fields(recs))==serialize(fields(e['records']));truth_score,truthrecs=reference(r,tr['truth_key'],model,True);numeric_records+=8;known_exact=[rr['selected_plaintext'] for rr in truthrecs]==tr['truth_streams']
            if r['rate']=='0.03':
                improving_full=0
                for aa,bb in list(combinations(range(23),2))[:12]:
                    new=list(k);new[aa],new[bb]=new[bb],new[aa];score,recs=reference(r,new,model);improving_full+=score>best;full_candidates+=1
                subset.append(dict(request_index=i,language=tr['language'],candidate_model=model,transpositions=[[0,j] for j in range(1,13)],independent_full_keys=12,improving_in_subset=improving_full,whole_full_neighborhood_unqualified=True))
        texts=[rr['selected_plaintext'] for rr in e['records']];modelrows.append(dict(request_index=i,language=tr['language'],rate=tr['rate'],model=model,matching=model==tr['language'],edit_errors=sum(distance(a,b) for a,b in zip(tr['truth_streams'],texts)),exact_request=texts==tr['truth_streams'],selected_score=serialize(best),true_key_full_bestpath_score=serialize(truth_score),known_key_bestpath_exact=known_exact))
    best=max(a['selected_score'] for a in arms.values());winners=sorted(m for m,a in arms.items() if a['selected_score']==best);display=min(winners,key=lambda m:(tuple(arms[m]['selected_key']),m));chosen=arms[display];model=winners[0] if len(winners)==1 else None
    for name,value in serialize(dict(winning_models=winners,selected_model=model,model_identity_ambiguous=len(winners)>1,display_model=display,selected_key=chosen['selected_key'],selected_score=best,selected_records=chosen['selected_records'],all_conditional_converged=all(a['all_conditional_converged'] for a in arms.values()),conditional_proposals=sum(a['conditional_proposals'] for a in arms.values()))).items():assert s[name]==value
    if r['rate']=='0':assert (model,chosen['selected_key'],winners)==(old['selected_model'],old['selected_key'],old['winning_models']) and serialize(fields(chosen['selected_records']))==fields(old['selected_records'])
    texts=[rr['selected_plaintext'] for rr in chosen['selected_records']];k=chosen['selected_key'];obs=tr['truth_observed_symbols'];edits=sum(distance(a,b) for a,b in zip(tr['truth_streams'],texts));before=baseline_recovery[r['request_id']];rows.append(dict(request_index=i,original_request_index=oldindex,request_id=r['request_id'],language=tr['language'],rate=tr['rate'],target_characters=480,edit_errors=edits,CER=edits/480,old_edit_errors=before['edit_errors'],improved=edits<before['edit_errors'],regressed=edits>before['edit_errors'],exact_request=texts==tr['truth_streams'],exact_messages=sum(a==b for a,b in zip(tr['truth_streams'],texts)),selected_model=model,model_correct=model==tr['language'],observed_key_exact=all(k[j]==tr['truth_key'][j] for j in obs),observed_key_agreement=sum(k[j]==tr['truth_key'][j] for j in obs)/len(obs),possible_basis_symbols=ps,possible_basis_key_agreement=sum(k[j]==tr['truth_key'][j] for j in ps)/len(ps),unreachable_symbols=23-len(ps),conditional_unreachable_key_completions=factorial(23-len(ps)),all_conditional_converged=s['all_conditional_converged'],selected_key=k,selected_plaintexts=texts));dump(O/'audit_progress.json',dict(requests=i+1,trials=trials_checked,literal_points=points,conditional_neighbors=neighbors,full_subset_keys=full_candidates,independent_numeric_message_records=numeric_records,seconds=time.perf_counter()-begin));print(load(O/'audit_progress.json'),flush=True)
    if time.perf_counter()-begin>3600:dump(O/'audit_incomplete.json',dict(requests=i+1,gates_not_scored=True));sys.exit(2)
assert (trials_checked,zero_trials,neighbors,full_candidates,numeric_records)==(32,16,8096,24,32);loss=[r for r in rows if r['rate']=='0.03'];assert len(loss)==2;gates=dict(zero_E236_trials_and_numeric_choices_exact=True,both_natural_loss_ten_percent=all(r['edit_errors']*10<=480 for r in loss),both_truth_observed_keys_exact=all(r['observed_key_exact'] for r in loss),both_source_profiles_correct=all(r['model_correct'] for r in loss),all_32_conditional_stops=all(r['all_conditional_converged'] for r in rows),each_language_no_worse_paired=all(r['edit_errors']<=r['old_edit_errors'] for r in loss),strict_pooled_loss_improvement=sum(r['edit_errors'] for r in loss)<sum(r['old_edit_errors'] for r in loss),both_loss_pooled_requests_exact=all(r['exact_request'] for r in loss));prior=prior_checks();dump(O/'recovery_rows.json',rows);dump(O/'model_rows.json',modelrows);dump(O/'full_subset_diagnostics.json',subset);s=dict(gates=gates,joint_supplied_length_key_gate=all(gates.values()),requests=4,trials=32,supplied_lengths=[120]*4,old_pooled_loss_edits=sum(r['old_edit_errors'] for r in loss),new_pooled_loss_edits=sum(r['edit_errors'] for r in loss),no_full_neighborhood_or_global_claim=True,adaptive_reused_passages=True,no_native_or_inferred_length_claim=True);dump(O/'summary.json',s);dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=145,source_key_start_request_length_reconstruction_exact=True,shared_qualified_trials=32,zero_trial_pairs=16,independent_literal_trajectory_points=points,independent_conditional_neighbors=8096,independent_full_subset_keys=24,independent_numeric_endpoint_message_records=32,length_conditioned_support_independent=True,profile_metrics_gates_exact=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(s)
