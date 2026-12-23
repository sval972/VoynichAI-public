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
O=Path('results/E249/v1');reg=load('data/metadata/E249_preregistration.json');begin=time.perf_counter()
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'validation.json').exists();q=subprocess.run([sys.executable,'-m','unittest','tests.test_E246_supplied_length_key_helpers','tests.test_E244_literal_forward_oracle','tests.test_compiled_length_channel_key','tests.test_compiled_channel_key','tests.test_alternating_channel_key','tests.test_length_conditioned_channel_graph','tests.test_sparse_trigram_channel_graph','tests.test_trigram_channel_graph'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 145 tests' in q.stderr,(q.stdout,q.stderr)
letters=load('results/E218/v1/letters.json');rank={a:i for i,a in enumerate(letters)};catalog=defaultdict(set)
for filename,binary in (('results/E201/v1/unigrams.jsonl',False),('results/E201/v1/bigrams.jsonl',True)):
    for line in Path(filename).read_text(encoding='utf-8').splitlines():
        r=json.loads(line)
        if r['active'] and(not binary or r['v2_safe']):catalog[r['ciphertext']].add(r['plaintext'])
catalog={g:sorted(ps) for g,ps in catalog.items()}
from hashlib import sha256
sourcecases=load('results/E243/v1/cases.json');selectedgroups=load('results/E243/v1/candidate_groups.json');roles=load('results/E212/v2/roles_frozen.json');oldkeys=[tr for tr in load('results/E223/v1/audit_only_truth.json') if tr['size']=='POOLED' and tr['kind']=='natural'];oldcommon=load('results/E226/v1/common_random_starts.json');expected=[]
assert len(oldkeys)==8
for tr in oldkeys:
    perm=tr['plaintext_to_symbol'];assert sorted(perm)==list(range(23)) and all(tr['truth_key'][perm[j]]==j for j in range(23));basis={g:sorted(''.join(letters[perm[rank[a]]] for a in p) for p in ps) for g,ps in catalog.items()}
    for rate in ('0','0.03'):
        src=[c for c in sourcecases if(c['message']['language'],c['message']['kind'],c['rate'])==(tr['language'],'natural',rate)];assert len(src)==4
        groups=next(c['selected_groups'] for c in selectedgroups if c['language']==tr['language']);assert [c['message']['group'] for c in src]==groups
        for c in src:
            assert sha(c['original_source_file'])==c['original_source_sha256'] and all(row['result']['tokens']==c['tokens'] for row in load(c['original_source_file'])) and c['message']['group'] not in roles[tr['language']]['context_fit']
        texts=[c['message']['truth'] for c in src];assert all(len(t)==120 for t in texts);obs=sorted({perm[rank[a]] for t in texts for a in t});rid=sha256(('E249_broader|'+tr['request_id']+'|'+rate).encode()).hexdigest()[:24]
        request=dict(request_id=rid,book=basis,streams=[c['tokens'] for c in src],rate=rate,lengths=[120]*4)
        ledger=dict(request_id=rid,source_key_request_id=tr['request_id'],language=tr['language'],kind='natural',replicate=tr['replicate'],rate=rate,source_case_ids=[c['case_id'] for c in src],source_files=[c['original_source_file'] for c in src],source_sha256=[c['original_source_sha256'] for c in src],source_units=[c['original_source_unit'] for c in src],source_message_ids=[c['message']['message_id'] for c in src],source_groups=[c['message']['group'] for c in src],truth_streams=texts,truth_key=tr['truth_key'],plaintext_to_symbol=perm,truth_observed_symbols=obs,role='AUDIT_ONLY_NOT_SOLVER_INPUT')
        expected.append((request,ledger,oldcommon[tr['request_id']]))
expected.sort(key=lambda z:z[0]['request_id']);requests=load(O/'requests.json');ledger=load(O/'audit_only_truth.json');common=load(O/'common_random_starts.json');assert len(expected)==16 and requests==[r for r,tr,c in expected] and ledger==[tr for r,tr,c in expected] and common=={r['request_id']:c for r,tr,c in expected}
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
for i,(r,entry) in enumerate(zip(requests,ledger)):
    tr=entry;s=load(O/f'searches/{i:02d}.json')['result'];assert s['request_id']==r['request_id'] and s['supplied_lengths']==[120]*4;u={a:F(1) for a in letters};pair={(a,b):F(1) for a in letters for b in letters};first=SparseTrigramChannelGraph(r['book'],u,pair,F(r['rate'])).parse(r['streams'][0])['selected_plaintext'];assert s['uniform_first_base_reading']==first;ps=support(r['book'],r['streams'],F(r['rate']));assert s['possible_basis_symbols']==ps;arms={}
    for model in ('LA','EN'):
        w=W[model];g=CompiledLengthChannelKey(r['book'],{p[0]:v for p,v in w.items() if len(p)==1},{p:v for p,v in w.items() if len(p)==2},F(r['rate']),r['streams'],[120]*4,{p:v for p,v in w.items() if len(p)==3});counts=Counter(first);a=sorted(range(23),key=lambda j:(-counts[letters[j]],j));b=sorted(range(23),key=lambda j:(-fit[model]['unigrams'][letters[j]],j));freq=[None]*23
        for aa,bb in zip(a,b):freq[aa]=bb
        starts=[freq]+common[r['request_id']];saved=s['candidate_models'][model];assert starts==saved['initial_keys'];trials=[search(g,k,100) for k in starts];assert serialize(trials)==saved['restarts'];trials_checked+=4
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
    texts=[rr['selected_plaintext'] for rr in chosen['selected_records']];k=chosen['selected_key'];obs=tr['truth_observed_symbols'];edits=sum(distance(a,b) for a,b in zip(tr['truth_streams'],texts));rows.append(dict(request_index=i,replicate=tr['replicate'],request_id=r['request_id'],language=tr['language'],rate=tr['rate'],target_characters=480,edit_errors=edits,CER=edits/480,known_key_edit_errors=0,exact_request=texts==tr['truth_streams'],exact_messages=sum(a==b for a,b in zip(tr['truth_streams'],texts)),selected_model=model,model_correct=model==tr['language'],observed_key_exact=all(k[j]==tr['truth_key'][j] for j in obs),observed_key_agreement=sum(k[j]==tr['truth_key'][j] for j in obs)/len(obs),possible_basis_symbols=ps,possible_basis_key_agreement=sum(k[j]==tr['truth_key'][j] for j in ps)/len(ps),unreachable_symbols=23-len(ps),conditional_unreachable_key_completions=factorial(23-len(ps)),all_conditional_converged=s['all_conditional_converged'],selected_key=k,selected_plaintexts=texts));dump(O/'audit_progress.json',dict(requests=i+1,trials=trials_checked,literal_points=points,conditional_neighbors=neighbors,full_subset_keys=full_candidates,independent_numeric_message_records=numeric_records,seconds=time.perf_counter()-begin));print(load(O/'audit_progress.json'),flush=True)
    if time.perf_counter()-begin>5400:dump(O/'audit_incomplete.json',dict(requests=i+1,gates_not_scored=True));sys.exit(2)
assert (trials_checked,neighbors,full_candidates,numeric_records)==(128,32384,96,128);loss=[r for r in rows if r['rate']=='0.03'];zero=[r for r in rows if r['rate']=='0'];assert len(loss)==len(zero)==8
gates=dict(all_eight_zero_requests_exact=all(r['exact_request'] for r in zero),all_zero_truth_observed_keys_exact=all(r['observed_key_exact'] for r in zero),each_loss_one_percent=all(r['edit_errors']*100<=480 for r in loss),all_loss_truth_observed_keys_exact=all(r['observed_key_exact'] for r in loss),all_loss_closed_set_profiles_correct=all(r['model_correct'] for r in loss),all128_conditional_stops=all(r['all_conditional_converged'] for r in rows),all_eight_loss_requests_exact=all(r['exact_request'] for r in loss),all_matching_true_key_parses_exact_and_supplied_lengths_respected=all(m['known_key_bestpath_exact'] for m in modelrows if m['matching']) and all(len(t)==120 for r in rows for t in r['selected_plaintexts']))
prior=prior_checks();dump(O/'recovery_rows.json',rows);dump(O/'model_rows.json',modelrows);dump(O/'full_subset_diagnostics.json',subset);s=dict(gates=gates,joint_broader_supplied_length_key_gate=all(gates.values()),requests=16,trials=128,distinct_passages=8,supplied_lengths=[120]*4,pooled_loss_edits=sum(r['edit_errors'] for r in loss),loss_target_characters=3840,no_full_neighborhood_or_global_claim=True,adaptive_reused_sourceworks=True,no_native_or_inferred_length_claim=True);dump(O/'summary.json',s);dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=145,source_key_start_request_length_reconstruction_exact=True,shared_qualified_trials=128,independent_literal_trajectory_points=points,independent_conditional_neighbors=32384,independent_full_subset_keys=96,independent_numeric_endpoint_message_records=128,length_conditioned_support_independent=True,profile_metrics_gates_exact=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(s)
