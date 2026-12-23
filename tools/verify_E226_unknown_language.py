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
O=Path('results/E226/v1');reg=load('data/metadata/E226_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'validation.json').exists();begin=time.perf_counter()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_exact_ngram_key','tests.test_E226_unknown_language_helpers'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 26 tests' in q.stderr
source=load('results/E223/v1/requests.json');oldtruth=load('results/E223/v1/audit_only_truth.json');oldstarts=load('results/E223/v1/initial_keys.json');requests=load(O/'requests.json');ledger=load(O/'audit_only_truth.json');common=load(O/'common_random_starts.json');expected=sorted([(i,r,tr) for i,(r,tr) in enumerate(zip(source,oldtruth)) if len(r['streams'])==4],key=lambda z:z[1]['request_id'])
assert requests==[dict(request_id=r['request_id'],streams=r['streams']) for i,r,tr in expected]
assert ledger==[dict(source_request_index=i,truth=tr,role='AUDIT_ONLY_NOT_SOLVER_INPUT') for i,r,tr in expected]
for i,r,tr in expected:
    out=[]
    for n in range(1,4):
        k=list(range(23));seed=int(sha256(f"E223_start|{tr['language']}|{tr['replicate']}|{n}".encode()).hexdigest(),16);random.Random(seed).shuffle(k);out.append(k)
    assert common[r['request_id']]==out==oldstarts[r['request_id']][1:]
assert set(common)=={r['request_id'] for r in requests}
letters=load('results/E218/v1/letters.json');fit=load('results/E212/v2/context_counts.json');export=load('results/E221/v1/context_weights.json');weights={m:{tuple(z['term']):F(*z['weight']) for z in export[m]['3']} for m in ('LA','EN')}
def literal(streams,key,w):
    score=F(1)
    for s in streams:
        text=[key[v] for v in s]
        for j in range(len(text)):score*=w[tuple(text[max(0,j-2):j+1])]
    return score
rows=[];modelrows=[];trajectory_scores=0;neighbors=0;proposals=0;baseline_exact=0
for index,(r,z) in enumerate(zip(requests,ledger)):
    tr=z['truth'];saved=load(O/f'searches/{index:02d}.json');assert saved['request_index']==index and saved['result']['request_id']==r['request_id'];result=saved['result'];arms={}
    for model in ('LA','EN'):
        c=Counter(r['streams'][0]);left=sorted(range(23),key=lambda v:(-c[v],v));right=sorted(range(23),key=lambda v:(-fit[model]['unigrams'][letters[v]],v));k=[None]*23
        for a,b in zip(left,right):k[a]=b
        starts=[k]+common[r['request_id']];g=ExactNgramKey(count_streams(r['streams'],23,3),weights[model],23,3);trials=[g.search(key,100) for key in starts];old=result['candidate_models'][model]
        assert serialize(trials)==old['restarts'] and starts==old['initial_keys']
        if model==tr['language']:
            baseline=load(f"results/E223/v1/searches/{z['source_request_index']:02d}_MATCHING.json")['result'];assert starts==baseline['initial_keys'] and serialize(trials)==baseline['restarts'];baseline_exact+=4
        for trial in trials:
            previous=None;seen=set()
            for t in trial['trajectory']:
                key=tuple(t['key']);assert key not in seen;seen.add(key);score=literal(r['streams'],key,weights[model])
                if previous is None:assert t['ratio']==1 and t['pair'] is None
                else:assert score>previous and score/previous==t['ratio']
                previous=score;trajectory_scores+=1
            assert previous==trial['score'];improving=0;key=trial['key']
            for a,b in combinations(range(23),2):
                new=list(key);new[a],new[b]=new[b],new[a];improving+=literal(r['streams'],new,weights[model])>previous;neighbors+=1
            assert trial['converged']==(improving==0)
        best=max(t['score'] for t in trials);chosen=min((j for j,t in enumerate(trials) if t['score']==best),key=lambda j:(tuple(trials[j]['key']),j));key=trials[chosen]['key'];pc=sum(len(t['trajectory'])*253 for t in trials);proposals+=pc
        expectedarm=dict(initial_keys=starts,restarts=trials,chosen_restart=chosen,selected_key=key,selected_score=best,all_restarts_converged=all(t['converged'] for t in trials),proposal_evaluations=pc);assert old==serialize(expectedarm);arms[model]=expectedarm
        decoded=[''.join(letters[key[v]] for v in s) for s in r['streams']];correct=sum(sum(a==b for a,b in zip(s,t)) for s,t in zip(decoded,tr['truth_streams']));T=literal(r['streams'],tr['truth_key'],weights[model]);exact=decoded==tr['truth_streams'];category='observed_correct' if exact else 'wrong_selected_above_truth' if best>T else 'truth_above_selected' if T>best else 'wrong_tied_with_truth'
        modelrows.append(dict(request_index=index,request_id=r['request_id'],language=tr['language'],replicate=tr['replicate'],kind=tr['kind'],candidate_model=model,arm='MATCHING' if model==tr['language'] else 'OTHER_LANGUAGE',target_characters=480,correct_characters=correct,exact_request=exact,selected_score=serialize(best),truth_score=serialize(T),objective_certificate=category,proposal_evaluations=pc))
    assert arms['LA']['initial_keys'][1:]==arms['EN']['initial_keys'][1:]
    best=max(a['selected_score'] for a in arms.values());winners=sorted(m for m,a in arms.items() if a['selected_score']==best);display=min(winners,key=lambda m:(tuple(arms[m]['selected_key']),m));model=winners[0] if len(winners)==1 else None;key=arms[display]['selected_key'];allconv=all(a['all_restarts_converged'] for a in arms.values())
    for field,value in dict(winning_models=winners,selected_model=model,model_identity_ambiguous=len(winners)>1,display_model=display,selected_key=key,selected_score=serialize(best),all_restarts_converged=allconv,proposal_evaluations=sum(a['proposal_evaluations'] for a in arms.values())).items():assert result[field]==value
    decoded=[''.join(letters[key[v]] for v in s) for s in r['streams']];correct=sum(sum(a==b for a,b in zip(s,t)) for s,t in zip(decoded,tr['truth_streams']));present=tr['observed_symbols'];kc=sum(key[v]==tr['truth_key'][v] for v in present)
    rows.append(dict(request_index=index,request_id=r['request_id'],language=tr['language'],kind=tr['kind'],replicate=tr['replicate'],source_request_index=z['source_request_index'],selected_model=model,winning_models=winners,model_ambiguous=len(winners)>1,model_correct_for_natural=model==tr['language'] if tr['kind']=='natural' else None,shuffled_label_origin_only=tr['kind']=='shuffled',target_characters=480,correct_characters=correct,character_agreement=correct/480,exact_request=decoded==tr['truth_streams'],exact_source_messages=sum(s==t for s,t in zip(decoded,tr['truth_streams'])),observed_symbols=len(present),correct_observed_assignments=kc,observed_key_agreement=kc/len(present),unused_symbols=23-len(present),indistinguishable_unused_completions=factorial(23-len(present)),decoded_streams=decoded,selected_key=key,selected_score=serialize(best),all_restarts_converged=allconv,known_language_baseline_exact=next(z for z in load('results/E223/v1/recovery_rows.json') if z['request_id']==r['request_id'] and z['arm']=='MATCHING')['exact_request']))
    dump(O/'audit_progress.json',dict(completed_requests=index+1,trajectory_scores=trajectory_scores,final_neighbors=neighbors,baseline_trials_exact=baseline_exact,seconds=time.perf_counter()-begin));print(load(O/'audit_progress.json'),flush=True)
    if time.perf_counter()-begin>3600:dump(O/'audit_incomplete.json',dict(completed_requests=index+1,metrics_not_scored=True));sys.exit(2)
assert len(rows)==16 and len(modelrows)==32 and neighbors==32384 and baseline_exact==64
stats=[]
for lang in ('LA','EN'):
    for kind in ('natural','shuffled'):
        rr=[r for r in rows if(r['language'],r['kind'])==(lang,kind)];N=480*len(rr);C=sum(r['correct_characters'] for r in rr)
        stats.append(dict(language=lang,kind=kind,requests=len(rr),target_characters=N,correct_characters=C,character_agreement=C/N,exact_requests=sum(r['exact_request'] for r in rr),exact_source_message_evaluations=sum(r['exact_source_messages'] for r in rr),natural_correct_model_requests=sum(r['model_correct_for_natural'] is True for r in rr) if kind=='natural' else None,ambiguous_model_requests=sum(r['model_ambiguous'] for r in rr),selected_profile_counts=dict(Counter(r['selected_model'] or 'AMBIGUOUS' for r in rr))))
def natural(l):return next(z for z in stats if(z['language'],z['kind'])==(l,'natural'))
gates=dict(all_natural_models_correct=all(r['model_correct_for_natural'] for r in rows if r['kind']=='natural'),natural_ninety_percent_each=all(natural(l)['character_agreement']>=.9 for l in ('LA','EN')),one_exact_natural_each=all(natural(l)['exact_requests']>=1 for l in ('LA','EN')),all_restarts_converged=all(r['all_restarts_converged'] for r in rows),interface_start_score_selection_exact=True)
dump(O/'recovery_rows.json',rows);dump(O/'model_rows.json',modelrows);dump(O/'strata.json',stats);dump(O/'summary.json',dict(gates=gates,joint_unknown_language_gate=all(gates.values()),requests=16,restarts=128,proposal_evaluations=proposals,source_language_not_solver_input=True,true_profile_E223_baseline_trials_exact=64,closed_two_profiles_not_arbitrary_language_or_semantic_refusal=True,prior_exposed_FIT=True,no_native_or_translation_claim=True))
prior=prior_checks();dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=26,source_interfaces_shared_random_starts_model_specific_frequency_exact=True,restarts_exact=128,shared_qualified_full_proposal_replay=True,independent_literal_trajectory_scores=trajectory_scores,independent_literal_final_neighbors=neighbors,true_profile_E223_baseline_trials_exact=64,independent_model_key_tie_selection_metrics_gates=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(load(O/'summary.json'),flush=True)
