from pathlib import Path
from itertools import permutations
from fractions import Fraction
import sys,random,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.exact_char_prior import fit_prior,fraction_record
from src.statistics.unanchored_literal_search import CipherFactors,search_unanchored
from tools.E696_independent_search import DirectLogPrior,changed,decoded,replay
for n in ['preregistration','float_policy_binding','code_freeze']:verify_bindings(load('data/metadata/E696_'+n+'.json')['bindings'])
suite=unittest.defaultTestLoader.discover('tests',pattern='test_unanchored_literal_search.py');assert suite.countTestCases()==26 and unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful();cfg=load('data/metadata/E696_preregistration.json');rng=random.Random(696);cases=[];totals=dict(keys=0,all_possible_moves=0,search_proposals=0,exact_optimum_found_cases=0,missed_optimum_cases=0);maxerror=maxdrift=0.0
for ci in range(512):
    A=rng.randint(2,4);n=rng.randint(1,min(3,A));alphabet=list('ABCD'[:A]);columns=[f'c{i}' for i in range(n)];units=columns+[rng.choice(columns) for _ in range(rng.randint(0,10))];rng.shuffle(units);training=[''.join(rng.choice(alphabet) for _ in range(rng.randint(0,15))) for _ in range(rng.randint(0,10))];model=fit_prior(training,2,alphabet);factors=CipherFactors(units,alphabet,model);direct=DirectLogPrior(model);keys=list(permutations(range(A),n));ids={k:i for i,k in enumerate(keys)};adj={i:set() for i in range(len(keys))};maprows=[];moves=[];err=0.0
    rename={u:'renamed_'+str(n-i) for i,u in enumerate(columns)};renamed=CipherFactors([rename[u] for u in units],alphabet,model)
    for ki,key in enumerate(keys):
        text=decoded(units,alphabet,columns,key);assert text==factors.text(key);value=direct.exact.score(text);assert value==factors.exact.score(text);log=direct.score(text);err=max(err,abs(log-factors.log_score(key)));contrib=factors.contributions(key);maprows.append(dict(key_indices=list(key),projected_text=text,exact_score=fraction_record(value)))
        mapped={rename[u]:key[i] for i,u in enumerate(columns)};transported=[mapped[u] for u in renamed.columns];assert abs(renamed.log_score(transported)-log)<1e-9
        for i in range(n):
            for c in range(A):
                delta,new,updates=factors.delta(key,contrib,i,c);expected=changed(key,i,c);assert new==expected and len(set(new))==n and len(new)==n;d=direct.score(decoded(units,alphabet,columns,new))-log;err=max(err,abs(delta-d));assert abs(delta-d)<1e-9;updated=list(contrib)
                for j,v in updates.items():updated[j]=v
                assert abs(sum(updated)-factors.log_score(new))<1e-9;adj[ki].add(ids[new]);moves.append([ki,i,c,ids[new],delta])
    reached={0};front=[0]
    while front:
        for j in adj[front.pop()]-reached:reached.add(j);front.append(j)
    assert len(reached)==len(keys)
    result=search_unanchored(units,alphabet,model,696000+ci,3,120);audit=replay(units,alphabet,model,result);best=max(Fraction(int(r['exact_score']['numerator']),int(r['exact_score']['denominator'])) for r in maprows);found=Fraction(int(result['best_retained_exact_score']['numerator']),int(result['best_retained_exact_score']['denominator']));assert found<=best;success=found==best;totals['keys']+=len(keys);totals['all_possible_moves']+=len(moves);totals['search_proposals']+=audit['proposal_count'];totals['exact_optimum_found_cases']+=int(success);totals['missed_optimum_cases']+=int(not success);maxerror=max(maxerror,err,audit['maximum_log_delta_discrepancy']);maxdrift=max(maxdrift,result['maximum_recenter_drift']);cases.append(dict(case=ci,units=units,alphabet=alphabet,training_strings=training,model=model,all_exact_maps=maprows,all_move_edges_and_deltas=moves,move_graph_connected=True,search_result=result,independent_replay=audit,exhaustive_best=fraction_record(best),heuristic_found_exhaustive_best=success,maximum_delta_error=err))
assert maxerror<1e-9 and maxdrift<1e-9
out=Path('results/E696/v1/QUALIFICATION');out.mkdir(parents=True,exist_ok=False);savegz(out/'all_synthetic_cases_and_traces.jsonl.gz',cases);dump(out/'summary.json',dict(all_complete=True,fixtures=26,cases=512,**totals,maximum_log_delta_discrepancy=maxerror,maximum_recenter_drift=maxdrift,all_move_graphs_connected=True,all_proposals_and_exact_candidates_independently_replayed=True,sourcefree_only=True,no_global_optimum_claim_for_future_inputs=True));print(load(out/'summary.json'))
