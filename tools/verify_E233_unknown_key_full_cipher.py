from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict,Counter
from hashlib import sha256
from itertools import combinations
from math import factorial
import sys,json,time,subprocess
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.run_E211_context_graph import serialize
from src.statistics.compiled_channel_key import CompiledChannelKey
from src.statistics.sparse_trigram_channel_graph import SparseTrigramChannelGraph
from src.statistics.alternating_channel_key import search
O=Path('results/E233/v1');reg=load('data/metadata/E233_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'validation.json').exists();begin=time.perf_counter()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_E233_unknown_key_full_cipher_helpers','tests.test_alternating_channel_key','tests.test_compiled_channel_key','tests.test_exact_ngram_key'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 78 tests' in q.stderr,(q.stdout,q.stderr)
letters=load('results/E218/v1/letters.json');rank={a:i for i,a in enumerate(letters)};book=defaultdict(set)
for file,binary in (('results/E201/v1/unigrams.jsonl',False),('results/E201/v1/bigrams.jsonl',True)):
    for line in Path(file).read_text(encoding='utf-8').splitlines():
        z=json.loads(line)
        if z['active'] and(not binary or z['v2_safe']):book[z['ciphertext']].add(z['plaintext'])
book={g:sorted(v) for g,v in book.items()};oldtruth=[z for z in load('results/E223/v1/audit_only_truth.json') if z['size']=='POOLED'];oldrequests={r['request_id']:r for r in load('results/E226/v1/requests.json')};oldrandom=load('results/E226/v1/common_random_starts.json');cases={(c['message_id'],c['kind'],c['rate']):c for c in load('results/E228/v1/cases.json')};prepared=[]
for truth in oldtruth:
    perm=truth['plaintext_to_symbol'];basis={g:sorted(''.join(letters[perm[rank[a]]] for a in p) for p in values) for g,values in book.items()}
    for rate in ('0','0.03'):
        source=[cases[mid,truth['kind'],rate] for mid in truth['source_message_ids']];assert [c['truth'] for c in source]==truth['truth_streams'];rid=sha256(f"E233_full|{truth['request_id']}|{rate}".encode()).hexdigest()[:24];r=dict(request_id=rid,book=basis,streams=[c['tokens'] for c in source],rate=rate)
        tr=dict(request_id=rid,source_request_id=truth['request_id'],language=truth['language'],kind=truth['kind'],replicate=truth['replicate'],rate=rate,source_case_ids=[c['case_id'] for c in source],source_units=[c['source_unit'] for c in source],source_message_ids=truth['source_message_ids'],truth_streams=truth['truth_streams'],truth_key=truth['truth_key'],plaintext_to_symbol=perm,truth_observed_symbols=truth['observed_symbols'],role='AUDIT_ONLY_NOT_SOLVER_INPUT');prepared.append((r,tr,oldrandom[truth['request_id']]))
prepared.sort(key=lambda z:z[0]['request_id']);requests=load(O/'requests.json');ledger=load(O/'audit_only_truth.json');common=load(O/'common_random_starts.json');assert requests==[r for r,tr,k in prepared] and ledger==[tr for r,tr,k in prepared] and common=={r['request_id']:k for r,tr,k in prepared}
export=load('results/E221/v1/context_weights.json');fit=load('results/E212/v2/context_counts.json');weights={m:{tuple(letters[v] for v in z['term']):F(*z['weight']) for z in export[m]['3']} for m in ('LA','EN')};oldE226={r['request_id']:load(f'results/E226/v1/searches/{i:02d}.json')['result'] for i,r in enumerate(load('results/E226/v1/requests.json'))};rows=[];modelrows=[];trajectorypoints=conditionalneighbors=baseline=fullneighbors=0;proposals=0;fullcerts=[];fullseen=set();initialchanged=0
def context(streams,key,weights):
    score=F(1)
    for s in streams:
        text=[key[v] for v in s]
        for j in range(len(text)):score*=weights[tuple(text[max(0,j-2):j+1])]
    return score
def distance(a,b):
    d=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        row=[i]
        for j,y in enumerate(b,1):row.append(min(d[j]+1,row[j-1]+1,d[j-1]+(x!=y)))
        d=row
    return d[-1]
def possible(g):
    symbols=set()
    for c in g.compiled:
        finish=[False]*(c['n']+1);finish[-1]=True
        for i in range(c['n']-1,-1,-1):finish[i]=any(finish[e[0]] for es in c['nodes'][i].values() for e in es)
        for i in range(c['n']):
            if c['reach'][i]:
                for es in c['nodes'][i].values():
                    for end,p,indices,ch,last,f in es:
                        if finish[end]:symbols.update(indices)
    return sorted(symbols)
for index,(r,tr) in enumerate(zip(requests,ledger)):
    saved=load(O/f'searches/{index:02d}.json');assert saved['request_index']==index;s=saved['result'];assert s['request_id']==r['request_id'];rate=F(0) if r['rate']=='0' else F(3,100)
    uniform=SparseTrigramChannelGraph(r['book'],{a:F(1) for a in letters},{(a,b):F(1) for a in letters for b in letters},rate).parse(r['streams'][0])['selected_plaintext'];assert s['uniform_first_base_reading']==uniform and uniform is not None
    if r['rate']=='0':assert uniform==''.join(letters[v] for v in oldrequests[tr['source_request_id']]['streams'][0])
    arms={};symbolsets=[]
    for model in ('LA','EN'):
        w=weights[model];start={p[0]:v for p,v in w.items() if len(p)==1};pair={p:v for p,v in w.items() if len(p)==2};tri={p:v for p,v in w.items() if len(p)==3};g=CompiledChannelKey(r['book'],start,pair,rate,r['streams'],tri);counts=Counter(uniform);left=sorted(range(23),key=lambda i:(-counts[letters[i]],i));right=sorted(range(23),key=lambda i:(-fit[model]['unigrams'][letters[i]],i));freq=[None]*23
        for a,b in zip(left,right):freq[a]=b
        starts=[freq]+common[r['request_id']];oldarm=s['candidate_models'][model];assert starts==oldarm['initial_keys'];trials=[search(g,k,100) for k in starts];assert serialize(trials)==oldarm['restarts'];proposals+=sum(t['conditional_proposals'] for t in trials)
        oldbaseline=oldE226[tr['source_request_id']]['candidate_models'][model]
        if r['rate']=='0':
            assert starts==oldbaseline['initial_keys']
            for t,old in zip(trials,oldbaseline['restarts']):
                assert t['key']==old['key'] and t['conditional_converged']==old['converged']
                assert [dict(key=p['key'],pair=p['pair'],ratio=serialize(p['previous_fixed_ratio'])) for p in t['trajectory']]==old['trajectory'];baseline+=1
        else:initialchanged+=starts[0]!=oldbaseline['initial_keys'][0]
        wi={(tuple(rank[a] for a in p)):v for p,v in w.items()}
        for t in trials:
            previous=None;seen=set()
            for p in t['trajectory']:
                key=tuple(p['key']);assert key not in seen;seen.add(key);inverse=[None]*23
                for a,b in enumerate(key):inverse[b]=a
                base=[[inverse[rank[a]] for a in text] for text in p['selected_plaintexts']];literal=context(base,key,wi);assert p['base_streams']==base and p['context_score']==literal and p['score']==p['channel_factor']*literal
                e=g.evaluate(key,cache=False);assert e['best_path_product']==p['score'] and [z['selected_plaintext'] for z in e['records']]==p['selected_plaintexts']
                if previous is not None:
                    assert p['score']>=p['previous_frozen_candidate_score']>previous['score'];a,b=p['pair'];new=list(previous['key']);new[a],new[b]=new[b],new[a];assert new==p['key'];candidate=context(previous['base_streams'],key,wi)*previous['channel_factor'];assert candidate==p['previous_frozen_candidate_score'] and candidate/previous['score']==p['previous_fixed_ratio'];assert p['score']/candidate==p['reparse_gain']
                previous=p;trajectorypoints+=1
            final=t['trajectory'][-1];improving=0
            for a,b in combinations(range(23),2):
                k=list(t['key']);k[a],k[b]=k[b],k[a];improving+=context(final['base_streams'],k,wi)>final['context_score'];conditionalneighbors+=1
            assert t['conditional_converged']==(improving==0)
        best=max(t['score'] for t in trials);chosen=min((j for j,t in enumerate(trials) if t['score']==best),key=lambda j:(tuple(trials[j]['key']),j));key=trials[chosen]['key'];e=g.evaluate(key,cache=False);allconv=all(t['conditional_converged'] is True for t in trials);expected=dict(initial_keys=starts,restarts=trials,chosen_restart=chosen,selected_key=key,selected_score=best,selected_records=e['records'],all_conditional_converged=allconv,conditional_proposals=sum(t['conditional_proposals'] for t in trials));assert serialize(expected)==oldarm;arms[model]=expected;ps=possible(g);symbolsets.append(ps)
        decoded=[z['selected_plaintext'] or '' for z in e['records']];edits=sum(distance(t,p) for t,p in zip(tr['truth_streams'],decoded));truth_e=g.evaluate(tr['truth_key'],cache=False);T=truth_e['best_path_product'];category='truth_key_above_selected' if T>best else 'selected_key_above_truth' if best>T else 'key_objective_tie';exact=decoded==tr['truth_streams']
        modelrows.append(dict(request_index=index,request_id=r['request_id'],language=tr['language'],kind=tr['kind'],rate=tr['rate'],replicate=tr['replicate'],candidate_model=model,arm='MATCHING' if model==tr['language'] else 'OTHER_LANGUAGE',target_characters=480,edit_errors=edits,CER=edits/480,exact_request=exact,exact_source_messages=sum(a==b for a,b in zip(tr['truth_streams'],decoded)),objective_certificate=category,selected_score=serialize(best),true_key_full_bestpath_score=serialize(T),known_key_bestpath_exact=[z['selected_plaintext'] for z in truth_e['records']]==tr['truth_streams'],all_conditional_converged=allconv))
        if tr['kind']=='natural' and tr['rate']=='0.03' and model==tr['language'] and tr['language'] not in fullseen:
            fullseen.add(tr['language']);improvements=0;equal=0;numeric=F(1)
            for a,b in combinations(range(23),2):
                k=list(key);k[a],k[b]=k[b],k[a];rename={letter:letters[k[i]] for i,letter in enumerate(letters)};mapped={glyph:[''.join(rename[z] for z in p) for p in values] for glyph,values in r['book'].items()};other=SparseTrigramChannelGraph(mapped,start,pair,rate,tri);score=F(1)
                for tokens in r['streams']:score*=other.parse(tokens)['best_path_weight']
                improvements+=score>best;equal+=score==best;fullneighbors+=1
            fullcerts.append(dict(request_index=index,request_id=r['request_id'],language=tr['language'],candidate_model=model,conditional_endpoint=True,full_improving_neighbors=improvements,full_equal_neighbors=equal,full_neighbors=253,independent_renamed_book_sparse_reference=True))
    assert symbolsets[0]==symbolsets[1]==s['possible_basis_symbols'];best=max(z['selected_score'] for z in arms.values());winners=sorted(m for m,a in arms.items() if a['selected_score']==best);display=min(winners,key=lambda m:(tuple(arms[m]['selected_key']),m));model=winners[0] if len(winners)==1 else None;key=arms[display]['selected_key'];records=arms[display]['selected_records'];allconv=all(z['all_conditional_converged'] for z in arms.values());expected=dict(winning_models=winners,selected_model=model,model_identity_ambiguous=len(winners)>1,display_model=display,selected_key=key,selected_score=best,selected_records=records,all_conditional_converged=allconv,conditional_proposals=sum(z['conditional_proposals'] for z in arms.values()))
    for field,value in serialize(expected).items():assert s[field]==value
    if r['rate']=='0':
        old=oldE226[tr['source_request_id']];assert(model,key,winners)==(old['selected_model'],old['selected_key'],old['winning_models'])
    decoded=[z['selected_plaintext'] or '' for z in records];edits=sum(distance(a,b) for a,b in zip(tr['truth_streams'],decoded));present=tr['truth_observed_symbols'];possible_set=symbolsets[0]
    rows.append(dict(request_index=index,request_id=r['request_id'],language=tr['language'],kind=tr['kind'],rate=tr['rate'],replicate=tr['replicate'],selected_model=model,model_identity_ambiguous=len(winners)>1,model_correct_for_natural=model==tr['language'] if tr['kind']=='natural' else None,target_characters=480,decoded_characters=sum(map(len,decoded)),edit_errors=edits,CER=edits/480,exact_request=decoded==tr['truth_streams'],exact_source_messages=sum(a==b for a,b in zip(tr['truth_streams'],decoded)),decoded_streams=decoded,selected_key=key,truth_observed_key_agreement=sum(key[v]==tr['truth_key'][v] for v in present)/len(present),possible_basis_symbols=possible_set,possible_basis_key_agreement=sum(key[v]==tr['truth_key'][v] for v in possible_set)/len(possible_set),unreachable_symbols=23-len(possible_set),indistinguishable_unreachable_completions=factorial(23-len(possible_set)),all_conditional_converged=allconv))
    dump(O/'audit_progress.json',dict(requests=index+1,trajectory_points=trajectorypoints,conditional_neighbors=conditionalneighbors,zero_baseline_trials=baseline,full_neighbor_diagnostics=fullneighbors,seconds=time.perf_counter()-begin));print(load(O/'audit_progress.json'),flush=True)
    if time.perf_counter()-begin>3600:dump(O/'audit_incomplete.json',dict(completed_requests=index+1,metrics_not_scored=True));sys.exit(2)
assert len(rows)==32 and len(modelrows)==64 and baseline==128 and conditionalneighbors==64768 and fullneighbors==506;stats=[]
for lang in ('LA','EN'):
    for kind in ('natural','shuffled'):
        for rate in ('0','0.03'):
            rr=[r for r in rows if(r['language'],r['kind'],r['rate'])==(lang,kind,rate)];assert len(rr)==4;E=sum(r['edit_errors'] for r in rr)
            stats.append(dict(language=lang,kind=kind,rate=rate,requests=4,target_characters=1920,edit_errors=E,CER=E/1920,exact_requests=sum(r['exact_request'] for r in rr),exact_source_message_evaluations=sum(r['exact_source_messages'] for r in rr),correct_natural_model_requests=sum(r['model_correct_for_natural'] is True for r in rr) if kind=='natural' else None,model_ties=sum(r['model_identity_ambiguous'] for r in rr),selected_profile_counts=dict(Counter(r['selected_model'] or 'AMBIGUOUS' for r in rr))))
def natural(l):return next(z for z in stats if(z['language'],z['kind'],z['rate'])==(l,'natural','0.03'))
gg=dict(zero_E226_all128trials_selection_exact=True,natural_loss_ten_percent_each=all(natural(l)['CER']<=.1 for l in ('LA','EN')),one_exact_natural_loss_each=all(natural(l)['exact_requests']>=1 for l in ('LA','EN')),all_natural_loss_models_correct=all(r['model_correct_for_natural'] for r in rows if(r['kind'],r['rate'])==('natural','0.03')),all_registered_conditional_converged=all(r['all_conditional_converged'] for r in rows),source_interface_score_metrics_exact=True)
prior=prior_checks();dump(O/'recovery_rows.json',rows);dump(O/'model_rows.json',modelrows);dump(O/'strata.json',stats);dump(O/'full_neighbor_diagnostics.json',fullcerts);dump(O/'summary.json',dict(gates=gg,joint_unknown_key_full_cipher_gate=all(gg.values()),requests=32,models=64,restarts=256,conditional_proposals=proposals,zero_E226_baseline_trials=128,loss_model_frequency_starts_different_from_zero=initialchanged,conditional_not_full_neighborhood_convergence=True,full_neighborhood_diagnostic_cases=2,full_neighborhood_diagnostic_neighbors=506,language_families_known_two_profiles_only=True,adaptive_prior_exposed_FIT=True,no_native_or_translation_claim=True))
dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=78,source_book_keys_requests_random_starts_reconstruction_exact=True,shared_qualified_full_alternating_proposal_replay=256,independent_literal_context_trajectory_points=trajectorypoints,independent_literal_conditional_final_neighbors=64768,independent_renamed_book_sparse_full_neighbors=506,zero_E226_baseline_trials_exact=128,independent_endpoint_selection_metrics_gates=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(load(O/'summary.json'))
