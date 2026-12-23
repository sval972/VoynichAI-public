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
O=Path('results/E223/v1');reg=load('data/metadata/E223_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'validation.json').exists();begin=time.perf_counter()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_exact_ngram_key','tests.test_E223_shared_key_helpers'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 26 tests' in q.stderr
old=load('results/E218/v1/audit_only_truth.json');letters=load('results/E218/v1/letters.json');rank={c:i for i,c in enumerate(letters)};fit=load('results/E212/v2/context_counts.json');requests=load(O/'requests.json');ledger=load(O/'audit_only_truth.json');startsfile=load(O/'initial_keys.json');expectedr=[];expectedl=[];expecteds={}
def seed(s):return int(sha256(s.encode()).hexdigest(),16)
# Independently rebuild labels, opaque interfaces, short-only starts and shared information arms.
for lang in ('LA','EN'):
    natural=[z for z in old if z['language']==lang and z['kind']=='natural'];shuffled=[z for z in old if z['language']==lang and z['kind']=='shuffled'];assert len(natural)==len(shuffled)==4
    for rep in range(4):
        perm=list(range(23));random.Random(seed(f'E223_hidden|{lang}|{rep}')).shuffle(perm);inverse=[None]*23
        for a,b in enumerate(perm):inverse[b]=a
        short=[perm[rank[c]] for c in natural[0]['literal_truth']];freq=Counter(short);left=sorted(range(23),key=lambda v:(-freq[v],v));right=sorted(range(23),key=lambda v:(-fit[lang]['unigrams'][letters[v]],v));k=[None]*23
        for a,b in zip(left,right):k[a]=b
        starts=[k]
        for n in range(1,4):
            k=list(range(23));random.Random(seed(f'E223_start|{lang}|{rep}|{n}')).shuffle(k);starts.append(k)
        for kind,source in (('natural',natural),('shuffled',shuffled)):
            for size,n in (('SHORT',1),('POOLED',4)):
                selected=source[:n];rid=sha256(f'E223_request|{lang}|{rep}|{kind}|{size}'.encode()).hexdigest()[:24];streams=[[perm[rank[c]] for c in z['literal_truth']] for z in selected]
                expectedr.append(dict(request_id=rid,language=lang,streams=streams));expecteds[rid]=starts
                expectedl.append(dict(request_id=rid,language=lang,replicate=rep,kind=kind,size=size,source_request_ids=[z['request_id'] for z in selected],source_message_ids=[z['message_id'] for z in selected],truth_streams=[z['literal_truth'] for z in selected],truth_key=inverse,plaintext_to_symbol=perm,observed_symbols=sorted({v for s in streams for v in s}),role='AUDIT_ONLY_NOT_SOLVER_INPUT'))
assert requests==expectedr and ledger==expectedl and startsfile==expecteds and len(requests)==32
export=load('results/E221/v1/context_weights.json');weights={l:{tuple(z['term']):F(*z['weight']) for z in export[l]['3']} for l in ('LA','EN')}
def literal(streams,key,w):
    score=F(1)
    for symbols in streams:
        text=[key[v] for v in symbols]
        for i in range(len(text)):score*=w[tuple(text[max(0,i-2):i+1])]
    return score
rows=[];trajectories=0;neighbors=0;proposals=0
for i,(r,tr) in enumerate(zip(requests,ledger)):
    starts=expecteds[r['request_id']]
    for arm in ('MATCHING','OTHER_LANGUAGE'):
        lang=r['language'] if arm=='MATCHING' else ('EN' if r['language']=='LA' else 'LA');w=weights[lang];saved=load(O/f'searches/{i:02d}_{arm}.json');result=saved['result'];assert saved['request_index']==i and saved['arm']==arm and result['initial_keys']==starts
        g=ExactNgramKey(count_streams(r['streams'],23,3),w,23,3);replays=[g.search(k,100) for k in starts];assert serialize(replays)==result['restarts']
        for trial in replays:
            previous=None;seen=set()
            for t in trial['trajectory']:
                key=tuple(t['key']);assert key not in seen;seen.add(key);score=literal(r['streams'],key,w)
                if previous is None:assert t['ratio']==1 and t['pair'] is None
                else:assert score>previous and score/previous==t['ratio']
                previous=score;trajectories+=1
            assert previous==trial['score'];improving=0;endpoint=trial['key']
            for a,b in combinations(range(23),2):
                new=list(endpoint);new[a],new[b]=new[b],new[a];improving+=literal(r['streams'],new,w)>previous;neighbors+=1
            assert trial['converged']==(improving==0)
        best=max(t['score'] for t in replays);chosen=min((j for j,t in enumerate(replays) if t['score']==best),key=lambda j:(tuple(replays[j]['key']),j));key=replays[chosen]['key'];assert (result['chosen_restart'],result['selected_key'],result['selected_score'])==(chosen,key,serialize(best))
        count=sum(len(t['trajectory'])*253 for t in replays);assert result['proposal_evaluations']==count;proposals+=count;assert result['all_restarts_converged']==all(t['converged'] for t in replays)
        decoded=[''.join(letters[key[v]] for v in s) for s in r['streams']];correct=sum(sum(a==b for a,b in zip(s,t)) for s,t in zip(decoded,tr['truth_streams']));N=sum(map(len,decoded));exact=decoded==tr['truth_streams'];present=tr['observed_symbols'];kc=sum(key[v]==tr['truth_key'][v] for v in present);T=literal(r['streams'],tr['truth_key'],w)
        category='observed_correct' if exact else 'wrong_selected_above_truth' if best>T else 'truth_above_selected' if T>best else 'wrong_tied_with_truth'
        if exact:assert T==best and kc==len(present)
        rows.append(dict(request_index=i,request_id=r['request_id'],language=r['language'],replicate=tr['replicate'],kind=tr['kind'],size=tr['size'],arm=arm,source_messages=len(decoded),exact_source_messages=sum(s==t for s,t in zip(decoded,tr['truth_streams'])),target_characters=N,correct_characters=correct,character_agreement=correct/N,observed_symbols=len(present),correct_observed_assignments=kc,observed_key_agreement=kc/len(present),unused_symbols=23-len(present),indistinguishable_unused_completions=factorial(23-len(present)),exact_request=exact,all_restarts_converged=result['all_restarts_converged'],decoded_streams=decoded,selected_key=key,selected_score=serialize(best),truth_score=serialize(T),objective_certificate=category,proposal_evaluations=count))
        dump(O/'audit_progress.json',dict(completed_arms=len(rows),trajectory_scores=trajectories,final_neighbors=neighbors,seconds=time.perf_counter()-begin));print(load(O/'audit_progress.json'),flush=True)
        if time.perf_counter()-begin>3600:dump(O/'audit_incomplete.json',dict(completed_arms=len(rows),metrics_not_scored=True));sys.exit(2)
assert len(rows)==64 and neighbors==64768
stats=[]
for lang in ('LA','EN'):
    for kind in ('natural','shuffled'):
        for size in ('SHORT','POOLED'):
            for arm in ('MATCHING','OTHER_LANGUAGE'):
                rr=[z for z in rows if(z['language'],z['kind'],z['size'],z['arm'])==(lang,kind,size,arm)];N=sum(z['target_characters'] for z in rr);C=sum(z['correct_characters'] for z in rr)
                stats.append(dict(language=lang,kind=kind,size=size,arm=arm,requests=len(rr),source_message_evaluations=sum(z['source_messages'] for z in rr),target_characters=N,correct_characters=C,character_agreement=C/N,exact_requests=sum(z['exact_request'] for z in rr),exact_source_messages=sum(z['exact_source_messages'] for z in rr),mean_observed_key_agreement=sum(z['observed_key_agreement'] for z in rr)/len(rr),all_converged=all(z['all_restarts_converged'] for z in rr),objective_categories=dict(Counter(z['objective_certificate'] for z in rr))))
def get(l,size,arm):return next(z for z in stats if(z['language'],z['kind'],z['size'],z['arm'])==(l,'natural',size,arm))
gates=dict(pooled_matching_ninety_percent_each=all(get(l,'POOLED','MATCHING')['character_agreement']>=.9 for l in ('LA','EN')),one_exact_pooled_request_each=all(get(l,'POOLED','MATCHING')['exact_requests']>=1 for l in ('LA','EN')),pooled_matching_above_other_each=all(get(l,'POOLED','MATCHING')['character_agreement']>get(l,'POOLED','OTHER_LANGUAGE')['character_agreement'] for l in ('LA','EN')),pooled_matching_above_short_each=all(get(l,'POOLED','MATCHING')['character_agreement']>get(l,'SHORT','MATCHING')['character_agreement'] for l in ('LA','EN')),all_restarts_converged=all(z['all_restarts_converged'] for z in rows))
dump(O/'recovery_rows.json',rows);dump(O/'strata.json',stats);dump(O/'summary.json',dict(gates=gates,joint_shared_key_gate=all(gates.values()),requests=32,arms=64,restarts=256,proposal_evaluations=proposals,source_messages_per_language=4,key_permutations_per_language=4,repeated_sources_not_independent_texts=True,objective_categories_natural_pooled_matching=dict(Counter(z['objective_certificate'] for z in rows if z['kind']=='natural' and z['size']=='POOLED' and z['arm']=='MATCHING')),supplied_family_structure_language=True,prior_exposed_FIT=True,no_native_or_language_acceptance=True))
prior=prior_checks();dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=26,requests_ledgers_labels_starts_independently_rebuilt=True,source_model_versions_preserved=True,restarts_exact=256,shared_qualified_complete_proposal_replay=True,independent_literal_trajectory_scores=trajectories,independent_literal_final_neighbors=neighbors,endpoint_selection_truth_metrics_gates_exact=True,solver_inputs_exclude_truth=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(load(O/'summary.json'),flush=True)
