from pathlib import Path
from fractions import Fraction as F
from itertools import combinations,permutations
import sys,time,subprocess
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.run_E211_context_graph import serialize
from src.statistics.sparse_trigram_channel_graph import SparseTrigramChannelGraph
from src.statistics.partial_channel_key_bound import PartialChannelKeyBound
from tools.E240_three_cycle_helpers import graph
O=Path('results/E240/v1');reg=load('data/metadata/E240_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
amend=load('data/metadata/E240_execution_amendment_v2.json')
for p,h in amend['code'].items():assert sha(p)==h
snapshot=load(O/'resume_snapshot_v2.json')
for p,h in snapshot['hashes'].items():assert sha(p)==h
assert not (O/'validation_v2.json').exists();begin=time.perf_counter();letters=load('results/E218/v1/letters.json');export=load('results/E221/v1/context_weights.json');requests=load('results/E233/v1/requests.json');ledger=load('results/E233/v1/audit_only_truth.json')
q=subprocess.run([sys.executable,'-m','unittest','tests.test_E240_three_cycle_helpers','tests.test_partial_channel_key_bound','tests.test_compiled_channel_key','tests.test_sparse_trigram_channel_graph','tests.test_trigram_channel_graph'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 95 tests' in q.stderr,(q.stdout,q.stderr)
def distance(a,b):
    row=list(range(len(b)+1))
    for i,a0 in enumerate(a,1):
        new=[i]
        for j,b0 in enumerate(b,1):new.append(min(row[j]+1,new[j-1]+1,row[j-1]+(a0!=b0)))
        row=new
    return row[-1]
def reference(case,key):
    weights={tuple(letters[i] for i in z['term']):F(*z['weight']) for z in export[case['model']]['3']};start={p[0]:v for p,v in weights.items() if len(p)==1};pair={p:v for p,v in weights.items() if len(p)==2};tri={p:v for p,v in weights.items() if len(p)==3};rename=dict(zip(letters,(letters[i] for i in key)));book={glyph:[''.join(rename[a] for a in p) for p in values] for glyph,values in case['book'].items()};g=SparseTrigramChannelGraph(book,start,pair,F(3,100),tri);records=[g.parse(tokens) for tokens in case['streams']];score=F(1)
    for r in records:score*=r['best_path_weight'] if r['paths'] else F(0)
    return score,records
def fields(records):return [{k:v for k,v in r.items() if k!='score_scope'} for r in records]
total=checks=0;reports=[];cases=load(O/'cases.json')
assert [(r['request_index'],r['model']) for r in cases]==[(0,'LA'),(2,'EN')]
for case in cases:
    index=case['request_index'];assert (index,case['model']) in ((0,'LA'),(2,'EN'));original=requests[index]
    for p in ('request_id','book','streams','rate'):assert case[p]==original[p]
    old=load(f'results/E233/v1/searches/{index:02d}.json')['result']['candidate_models'][case['model']];key=case['initial_key'];assert key==old['selected_key'];baseline,baserecords=reference(case,key);assert serialize(baseline)==case['baseline_score']==old['selected_score'];savedbase=load(O/f'baseline_{index:02d}.json');assert savedbase['key']==key and savedbase['best_path_product']==serialize(baseline) and fields(savedbase['records'])==serialize(fields(baserecords));scores={tuple(key):baseline};records_by_best={};rows=[]
    for f in sorted((O/'units').glob(f'{index:02d}_*.json')):rows.extend(load(f))
    assert len(rows)==3795;expected=[]
    for a,b in combinations(range(23),2):new=list(key);new[a],new[b]=new[b],new[a];expected.append((dict(kind='swap',indices=[a,b],rotation=0),new))
    for a,b,c in combinations(range(23),3):
        for rotation in (1,2):
            new=list(key);new[a],new[b],new[c]=(key[b],key[c],key[a]) if rotation==1 else (key[c],key[a],key[b]);expected.append((dict(kind='cycle',indices=[a,b,c],rotation=rotation),new))
    assert len({tuple(k) for m,k in expected})==3795 and tuple(key) not in {tuple(k) for m,k in expected};b=PartialChannelKeyBound(graph(case,letters,export));best=baseline;chosen=None;swaps_equal=swaps_improve=cycles_improve=pruned=0
    for i,(row,(move,new)) in enumerate(zip(rows,expected)):
        assert row['move_index']==i and row['move']==move and row['key']==new;p=list(key)
        for v in move['indices']:p[v]=None
        assert row['partial_key']==p;upper=b.evaluate(p)['best_path_product'];assert row['upper_bound']==serialize(upper);score,recs=reference(case,new);scores[tuple(new)]=score;assert score<=upper and row['pruned']==(upper<=baseline)
        if row['pruned']:assert row['full_score'] is None and score<=baseline;pruned+=1
        else:assert row['full_score']==serialize(score)
        if move['kind']=='swap':swaps_improve+=score>baseline;swaps_equal+=score==baseline
        else:cycles_improve+=score>baseline
        if score>best or score==best and score>baseline and tuple(new)<tuple(chosen):best=score;chosen=new;records_by_best=dict(records=recs,move_index=i)
        total+=1
        if (i+1)%128==0:dump(O/'audit_progress_v2.json',dict(request_index=index,moves=i+1,full_candidate_parses=total,seconds=time.perf_counter()-begin));print(load(O/'audit_progress_v2.json'),flush=True)
        if time.perf_counter()-begin>3600:dump(O/'audit_incomplete_v2.json',dict(request_index=index,moves=i+1,gates_not_scored=True));sys.exit(2)
    assert swaps_improve==0 and swaps_equal==(1 if index==0 else 3)
    for row in rows:
        positions=row['move']['indices'];targets=[key[i] for i in positions]
        for assignments in permutations(targets):
            new=list(key)
            for i,t in zip(positions,assignments):new[i]=t
            assert scores[tuple(new)]<=F(*row['upper_bound']);checks+=1
    selected=load(O/f'selection_{index:02d}.json');assert selected['chosen_move_index']==(None if chosen is None else records_by_best['move_index'])
    if chosen is None:assert selected['selected'] is None;chosen=key;chosenrecords=baserecords
    else:
        e=selected['selected'];assert e['key']==chosen and e['best_path_product']==serialize(best) and fields(e['records'])==serialize(fields(records_by_best['records']));chosenrecords=records_by_best['records']
    tr=ledger[index];assert tr['request_id']==case['request_id'] and tr['language']==case['model'];oldtexts=[r['selected_plaintext'] for r in baserecords];newtexts=[r['selected_plaintext'] for r in chosenrecords];observed=tr['truth_observed_symbols']
    reports.append(dict(request_index=index,language=case['model'],baseline_score=serialize(baseline),selected_score=serialize(best),strict_score_improvement=best>baseline,improving_cycles=cycles_improve,improving_swaps=swaps_improve,equal_swaps=swaps_equal,pruned_moves=pruned,full_evaluated_moves=3795-pruned,old_edit_errors=sum(distance(a,b) for a,b in zip(tr['truth_streams'],oldtexts)),new_edit_errors=sum(distance(a,b) for a,b in zip(tr['truth_streams'],newtexts)),old_exact_messages=sum(a==b for a,b in zip(tr['truth_streams'],oldtexts)),new_exact_messages=sum(a==b for a,b in zip(tr['truth_streams'],newtexts)),old_observed_key_agreement=sum(key[i]==tr['truth_key'][i] for i in observed)/len(observed),new_observed_key_agreement=sum(chosen[i]==tr['truth_key'][i] for i in observed)/len(observed),selected_key=chosen,selected_plaintexts=newtexts,one_neighborhood_only=True))
assert total==7590 and checks==43516
for p,h in snapshot['hashes'].items():assert sha(p)==h
prior=prior_checks();dump(O/'case_summaries_v2.json',reports);dump(O/'summary_v2.json',dict(mathematical_qualification=True,english_three_cycle_escape=next(r['strict_score_improvement'] for r in reports if r['language']=='EN'),cases=2,independent_full_key_parses=7592,independent_full_message_parses=30368,bound_compatible_completion_checks=checks,all_pruning_safe=True,larger_bound_replay_shared_qualified_kernel=True,full_three_cycle_neighborhood_not_global_optimality=True,no_native_claim=True));dump(O/'validation_v2.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=95,full_score_expected_CompiledChannelKey_imported=False,bound_replay_shared_kernel=True,full_candidates_independent_renamed_sparse=7590,compatible_completion_checks=checks,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(load(O/'summary_v2.json'))
