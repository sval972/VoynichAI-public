from pathlib import Path
from hashlib import sha256
from itertools import combinations
from fractions import Fraction as F
import random,sys,time,subprocess
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.run_E211_context_graph import serialize
from tools.E244_literal_forward_oracle import numeric
from src.statistics.compiled_length_channel_key import CompiledLengthChannelKey
from src.statistics.alternating_channel_key import search
from src.statistics.length_conditioned_channel_graph import LengthConditionedChannelGraph
O=Path('results/E260/v1');reg=load('data/metadata/E260_preregistration.json');freeze=load('data/metadata/E260_actual_starts_freeze.json');begin=time.perf_counter()
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
for n,k in (('requests.json','requests_sha256'),('old_starts.json','old_starts_sha256'),('common_new_starts.json','common_starts_sha256')):assert sha(O/n)==freeze[k]
assert not (O/'validation.json').exists();q=subprocess.run([sys.executable,'-m','unittest','tests.test_E257_common_start_helpers','tests.test_E246_supplied_length_key_helpers','tests.test_E244_literal_forward_oracle','tests.test_compiled_length_channel_key','tests.test_compiled_channel_key','tests.test_alternating_channel_key','tests.test_length_conditioned_channel_graph','tests.test_sparse_trigram_channel_graph','tests.test_trigram_channel_graph'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 150 tests' in q.stderr,(q.stdout,q.stderr)
rng=random.Random(int(sha256(reg['namespace'].encode('utf-8')).hexdigest(),16));expected=[]
for _ in range(32):k=list(range(23));rng.shuffle(k);expected.append(k)
assert expected==load(O/'common_new_starts.json');requests=load(O/'requests.json');oldstarts=load(O/'old_starts.json');parent_requests=load('results/E249/v1/requests.json');truth=load('results/E249/v1/audit_only_truth.json');assert requests==[parent_requests[i] for i in reg['request_indices']];letters=load('results/E218/v1/letters.json');rank={a:i for i,a in enumerate(letters)};W={tuple(letters[i] for i in r['term']):F(*r['weight'])/23 for r in load('results/E221/v1/context_weights.json')['LA']['3']};trials=points=neighbors=nrecords=lex=0;allrows=[];case_rows=[];selections=load(O/'selections.json')
def edit(a,b):
    row=list(range(len(b)+1))
    for i,c in enumerate(a,1):
        current=[i]
        for j,d in enumerate(b,1):current.append(min(current[-1]+1,row[j]+1,row[j-1]+(c!=d)))
        row=current
    return row[-1]
def context(streams,k):
    v=F(1)
    for stream in streams:
        chars=[letters[k[i]] for i in stream]
        for j in range(len(chars)):v*=W[tuple(chars[max(0,j-2):j+1])]
    return v
def numeric_check(r,e):
    global nrecords
    k=e['key'];book={g:[''.join(letters[k[rank[a]]] for a in p) for p in ps] for g,ps in r['book'].items()};score=F(1)
    for tokens,z in zip(r['streams'],e['records']):
        text=z['selected_plaintext'];assert len(text)==120;got=numeric(book,tokens,F(r['rate']),W,[text],120);assert got==(z['paths'],F(*z['total_weight']),F(*z['best_path_weight']),z['best_paths'],[F(*z['selected_stream_weight'])]);assert F(*z['selected_stream_conditional_mass'])==got[4][0]/got[1];score*=got[2];nrecords+=1
    assert F(*e['best_path_product'])==score
def lexical(r,k):
    global lex
    book={g:[''.join(letters[k[rank[a]]] for a in p) for p in ps] for g,ps in r['book'].items()};g=LengthConditionedChannelGraph(book,{p[0]:v for p,v in W.items() if len(p)==1},{p:v for p,v in W.items() if len(p)==2},F(r['rate']),{p:v for p,v in W.items() if len(p)==3});out=[]
    for tokens in r['streams']:out.append(g.parse_length(tokens,120));lex+=1
    return out
def fields(rr):return [{k:v for k,v in r.items() if k!='score_scope'} for r in rr]
for case,(index,r) in enumerate(zip(reg['request_indices'],requests)):
    original=load(f'results/E249/v1/searches/{index:02d}.json')['result']['candidate_models']['LA'];assert oldstarts[case]==original['initial_keys'];tr=truth[index];assert tr['language']=='EN';g=CompiledLengthChannelKey(r['book'],{p[0]:v for p,v in W.items() if len(p)==1},{p:v for p,v in W.items() if len(p)==2},F(r['rate']),r['streams'],r['lengths'],{p:v for p,v in W.items() if len(p)==3});ps=load('results/E249/v1/recovery_rows.json')[index]['possible_basis_symbols'];outputs=[];metrics=[]
    for j,k in enumerate(oldstarts[case]+expected):
        row=load(O/'searches'/f'{index:02d}_{j:02d}.json');actual=search(g,k,100);e=g.evaluate(actual['key'],cache=False);assert row==dict(request_index=index,trial_index=j,kind='old_control' if j<4 else 'new_common_random',initial_key=k,result=serialize(actual),endpoint=serialize(e));numeric_check(r,serialize(e));trials+=1
        if j<4:assert row['result']==original['restarts'][j]
        previous=None
        for p in actual['trajectory']:
            inverse=[None]*23
            for a,b in enumerate(p['key']):inverse[b]=a
            streams=[[inverse[rank[a]] for a in text] for text in p['selected_plaintexts']];assert all(len(s)==120 for s in streams) and streams==p['base_streams'];factor=context(streams,p['key']);assert factor==p['context_score'] and p['score']==factor*p['channel_factor']
            if previous is not None:
                a,b=p['pair'];new=list(previous['key']);new[a],new[b]=new[b],new[a];assert new==p['key'];frozen=context(previous['base_streams'],new)*previous['channel_factor'];assert p['previous_frozen_candidate_score']==frozen and frozen/previous['score']==p['previous_fixed_ratio'] and p['score']>=frozen>previous['score'] and p['score']/frozen==p['reparse_gain']
            previous=p;points+=1
        improve=0
        for a,b in combinations(range(23),2):new=list(actual['key']);new[a],new[b]=new[b],new[a];improve+=context(previous['base_streams'],new)>previous['context_score'];neighbors+=1
        assert actual['conditional_converged']==(improve==0);texts=[z['selected_plaintext'] for z in e['records']];obs=tr['truth_observed_symbols'];m=dict(request_index=index,trial_index=j,kind=row['kind'],edit_errors=sum(edit(a,b) for a,b in zip(tr['truth_streams'],texts)),exact_reading=texts==tr['truth_streams'],exact_messages=sum(a==b for a,b in zip(tr['truth_streams'],texts)),truth_observed_key_agreement=sum(actual['key'][i]==tr['truth_key'][i] for i in obs)/len(obs),possible_key_agreement=sum(actual['key'][i]==tr['truth_key'][i] for i in ps)/len(ps),conditional_stop=actual['conditional_converged']);metrics.append(m);allrows.append(m);outputs.append(row);dump(O/'audit_progress.json',dict(request_index=index,trials=j+1,total_trials=trials,literal_points=points,conditional_neighbors=neighbors,numeric_message_records=nrecords,seconds=time.perf_counter()-begin));print(load(O/'audit_progress.json'),flush=True)
        if time.perf_counter()-begin>5400:dump(O/'audit_incomplete.json',dict(request_index=index,trials=j+1,gates_not_scored=True));sys.exit(2)
    best=max(F(*t['result']['score']) for t in outputs);winner=min((t for t in outputs if F(*t['result']['score'])==best),key=lambda t:(tuple(t['result']['key']),t['trial_index']));selected=selections[case];assert selected==dict(request_index=index,chosen_trial_index=winner['trial_index'],chosen_kind=winner['kind'],selected_score=serialize(best),selected_key=winner['result']['key'],selected_records=winner['endpoint']['records']);assert best>=F(*original['selected_score']);numeric_check(r,serialize(g.evaluate(tr['truth_key'],cache=False)));assert serialize(fields(lexical(r,selected['selected_key'])))==fields(selected['selected_records']);known=lexical(r,tr['truth_key']);knownerrors=sum(edit(a,b) for a,b in zip(tr['truth_streams'],[z['selected_plaintext'] for z in known]));chosenmetric=metrics[winner['trial_index']];case_rows.append(dict(request_index=index,rate=r['rate'],old_selected_errors=next(m['edit_errors'] for m in metrics if m['trial_index']==original['chosen_restart']),new_exact_trials=sum(m['exact_reading'] for m in metrics[4:]),new_total_trials=32,all_conditional_stops=all(m['conditional_stop'] for m in metrics),known_key_wrongprofile_errors=knownerrors,chosen_metrics=chosenmetric,chosen_kind=winner['kind'],chosen_trial_index=winner['trial_index'],chosen_score_at_least_old=True))
assert (trials,neighbors,nrecords,lex)==(72,18216,296,16);pred=dict(at_least_one_new_exact_reading_each=all(r['new_exact_trials']>0 for r in case_rows),all72_conditional_stops=all(r['all_conditional_stops'] for r in case_rows),chosen_exact_both=all(r['chosen_metrics']['exact_reading'] for r in case_rows));prior=prior_checks();dump(O/'trial_metrics.json',allrows);dump(O/'case_rows.json',case_rows);dump(O/'summary.json',dict(predictions=pred,joint_escape_prediction_pass=all(pred.values()),trials=72,new_trials=64,old_replays=8,no_native_or_generalization_or_language_id_claim=True));dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=150,independent_common_starts=32,qualified_trial_replays=72,literal_trajectory_points=points,independent_conditional_neighbors=18216,independent_numeric_message_records=296,qualified_independent_lexical_message_calls=16,old_replays_exact=True,all_source_metrics_selection_gates_exact=True,no_full_neighborhood_global_or_native_claim=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(load(O/'summary.json'))
