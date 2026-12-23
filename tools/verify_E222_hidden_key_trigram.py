from pathlib import Path
from fractions import Fraction as F
from collections import Counter
from hashlib import sha256
from itertools import combinations
from math import factorial
import sys,time,random,subprocess
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.run_E211_context_graph import serialize
from src.statistics.exact_ngram_key import ExactNgramKey,count_streams
O=Path('results/E222/v1');reg=load('data/metadata/E222_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'validation.json').exists()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_exact_ngram_key','tests.test_E222_trigram_search_helpers'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 26 tests' in q.stderr
requests=load('results/E218/v1/requests.json');ledger=load('results/E218/v1/audit_only_truth.json');letters=load('results/E218/v1/letters.json');fit=load('results/E212/v2/context_counts.json');export=load('results/E221/v1/context_weights.json');weights={l:{tuple(z['term']):F(*z['weight']) for z in export[l]['3']} for l in ('LA','EN')}
def literal(symbols,key,w):
    text=[key[i] for i in symbols];score=F(1)
    for i in range(len(text)):score*=w[tuple(text[max(0,i-2):i+1])]
    return score
rows=[];trajectories=0;neighbors=0;starts_checked=0;proposals=0;begin=time.perf_counter()
for i,(request,truth) in enumerate(zip(requests,ledger)):
    rid=request['request_id'];symbols=request['symbols'];assert rid==truth['request_id'];assert ''.join(letters[truth['truth_key'][v]] for v in symbols)==truth['literal_truth']
    freq=Counter(symbols);left=sorted(range(23),key=lambda v:(-freq[v],v));right=sorted(range(23),key=lambda v:(-fit[request['language']]['unigrams'][letters[v]],v));key=[None]*23
    for x,y in zip(left,right):key[x]=y
    starts=[key]
    for n in range(1,4):
        k=list(range(23));s=int(sha256(('E218_start|'+rid+'|'+str(n)).encode()).hexdigest(),16);random.Random(s).shuffle(k);starts.append(k)
    for arm in ('MATCHING','OTHER_LANGUAGE'):
        lang=request['language'] if arm=='MATCHING' else ('EN' if request['language']=='LA' else 'LA');w=weights[lang];saved=load(O/f'searches/{i:02d}_{arm}.json');result=saved['result'];assert saved['request_index']==i and saved['arm']==arm and result['initial_keys']==starts
        assert starts==load(f'results/E218/v1/searches/{i:02d}_{arm}.json')['result']['initial_keys']
        g=ExactNgramKey(count_streams([symbols],23,3),w,23,3);replays=[g.search(k,100) for k in starts];assert serialize(replays)==result['restarts'];starts_checked+=4
        for replay in replays:
            previous=None;visited=set()
            for j,t in enumerate(replay['trajectory']):
                key=tuple(t['key']);assert key not in visited;visited.add(key);score=literal(symbols,key,w)
                if previous is None:assert t['ratio']==1 and t['pair'] is None
                else:assert score>previous and score/previous==t['ratio']
                previous=score;trajectories+=1
            assert previous==replay['score'];key=replay['key'];improving=0
            for a,b in combinations(range(23),2):
                new=list(key);new[a],new[b]=new[b],new[a];improving+=literal(symbols,new,w)>previous;neighbors+=1
            assert replay['converged']==(improving==0)
        best=max(t['score'] for t in replays);chosen=min((j for j,t in enumerate(replays) if t['score']==best),key=lambda j:(tuple(replays[j]['key']),j));key=replays[chosen]['key'];assert (result['chosen_restart'],result['selected_key'],result['selected_score'])==(chosen,key,serialize(best))
        count=sum(len(t['trajectory'])*253 for t in replays);assert result['proposal_evaluations']==count;proposals+=count;assert result['all_restarts_converged']==all(t['converged'] for t in replays)
        decoded=''.join(letters[key[v]] for v in symbols);correct=sum(a==b for a,b in zip(decoded,truth['literal_truth']));present=truth['observed_symbols'];Kcorrect=sum(key[v]==truth['truth_key'][v] for v in present);T=literal(symbols,truth['truth_key'],w);exact=decoded==truth['literal_truth'];category='observed_correct' if exact else 'wrong_selected_above_truth' if best>T else 'truth_above_selected' if T>best else 'wrong_tied_with_truth'
        if exact:assert best==T and Kcorrect==len(present)
        rows.append(dict(request_index=i,request_id=rid,language=request['language'],kind=truth['kind'],arm=arm,target_characters=len(symbols),correct_characters=correct,character_agreement=correct/len(symbols),observed_symbols=len(present),correct_observed_assignments=Kcorrect,observed_key_agreement=Kcorrect/len(present),unused_symbols=len(truth['unused_symbols']),indistinguishable_unused_completions=factorial(len(truth['unused_symbols'])),exact_message=exact,all_restarts_converged=result['all_restarts_converged'],decoded=decoded,selected_key=key,selected_score=serialize(best),truth_score=serialize(T),objective_certificate=category,proposal_evaluations=count))
        dump(O/'audit_progress.json',dict(completed_arms=len(rows),restart_trajectory_scores=trajectories,final_neighbors=neighbors,seconds=time.perf_counter()-begin));print(load(O/'audit_progress.json'),flush=True)
        if time.perf_counter()-begin>3600:dump(O/'audit_incomplete.json',dict(completed_arms=len(rows),metrics_not_scored=True));sys.exit(2)
assert len(rows)==32 and starts_checked==128 and neighbors==32384
stats=[]
for lang in ('LA','EN'):
    for kind in ('natural','shuffled'):
        for arm in ('MATCHING','OTHER_LANGUAGE'):
            rr=[z for z in rows if(z['language'],z['kind'],z['arm'])==(lang,kind,arm)];N=sum(z['target_characters'] for z in rr);C=sum(z['correct_characters'] for z in rr)
            stats.append(dict(language=lang,kind=kind,arm=arm,messages=len(rr),target_characters=N,correct_characters=C,character_agreement=C/N,exact_messages=sum(z['exact_message'] for z in rr),mean_observed_key_agreement=sum(z['observed_key_agreement'] for z in rr)/len(rr),all_converged=all(z['all_restarts_converged'] for z in rr),objective_categories=dict(Counter(z['objective_certificate'] for z in rr))))
def get(l,a):return next(z for z in stats if(z['language'],z['kind'],z['arm'])==(l,'natural',a))
old=load('results/E218/v1/strata.json')
def getold(l):return next(z for z in old if(z['language'],z['kind'],z['arm'])==(l,'natural','MATCHING'))
gates=dict(matching_ninety_percent_each=all(get(l,'MATCHING')['character_agreement']>=.9 for l in ('LA','EN')),matching_above_other_each=all(get(l,'MATCHING')['character_agreement']>get(l,'OTHER_LANGUAGE')['character_agreement'] for l in ('LA','EN')),one_exact_each=all(get(l,'MATCHING')['exact_messages']>=1 for l in ('LA','EN')),matching_above_E218_each=all(get(l,'MATCHING')['character_agreement']>getold(l)['character_agreement'] for l in ('LA','EN')),all_restarts_converged=all(z['all_restarts_converged'] for z in rows))
dump(O/'recovery_rows.json',rows);dump(O/'strata.json',stats);dump(O/'summary.json',dict(gates=gates,joint_source_key_gate=all(gates.values()),requests=16,arm_results=32,restarts=128,proposal_evaluations=proposals,objective_categories_all_arms=dict(Counter(z['objective_certificate'] for z in rows)),objective_categories_natural_matching=dict(Counter(z['objective_certificate'] for z in rows if z['kind']=='natural' and z['arm']=='MATCHING')),supplied_family_structure_language=True,prior_exposed_FIT=True,not_native_or_unknown_language_decipherment=True))
prior=prior_checks();dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=26,restarts_exact=128,shared_qualified_complete_proposal_replay=True,independent_literal_trajectory_scores=trajectories,independent_literal_final_neighbors=neighbors,initial_seeds_endpoint_selection_metrics_and_gates_exact=True,solver_request_inputs_exclude_truth=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(load(O/'summary.json'),flush=True)
