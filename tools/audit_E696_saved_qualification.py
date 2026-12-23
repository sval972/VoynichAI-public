from pathlib import Path
from itertools import permutations
from collections import Counter,defaultdict
from fractions import Fraction
import sys,math
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E696_independent_search import DirectLogPrior,changed,decoded,replay
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','float_policy_binding','code_freeze','output_freeze','audit_code_freeze']:verify_bindings(load('data/metadata/E696_'+n+'.json')['bindings'])
cases=read('results/E696/v1/QUALIFICATION/all_synthetic_cases_and_traces.jsonl.gz');assert len(cases)==512;totals=dict(keys=0,all_possible_moves=0,search_proposals=0,exact_optimum_found_cases=0,missed_optimum_cases=0);audits=[];maxerror=0.0;misses=[]
frac=lambda r:Fraction(int(r['numerator']),int(r['denominator']))
for case in cases:
    columns=sorted(set(case['units']));alphabet=case['alphabet'];model=case['model'];counts=defaultdict(Counter)
    for s in case['training_strings']:
        history=['<BOS>','<BOS>']
        for c in list(s)+['<EOS>']:counts[tuple(history[-2:])][c]+=1;history.append(c)
    expected=[dict(context=list(ctx),outcomes=[[c,n] for c,n in sorted(v.items())],total=sum(v.values())) for ctx,v in sorted(counts.items())];assert expected==model['context_counts'];keys=list(permutations(range(len(alphabet)),len(columns)));ids={k:i for i,k in enumerate(keys)};direct=DirectLogPrior(model);logs=[];values=[]
    for key,r in zip(keys,case['all_exact_maps'],strict=True):
        text=decoded(case['units'],alphabet,columns,key);assert list(key)==r['key_indices'] and text==r['projected_text'];value=direct.exact.score(text);assert value==frac(r['exact_score']);values.append(value);logs.append(direct.score(text))
    adj={i:set() for i in range(len(keys))};expected_edges=len(keys)*len(columns)*len(alphabet);assert len(case['all_move_edges_and_deltas'])==expected_edges
    for ki,i,c,ni,d in case['all_move_edges_and_deltas']:
        assert ids[changed(keys[ki],i,c)]==ni;error=abs(d-(logs[ni]-logs[ki]));maxerror=max(maxerror,error);assert error<1e-9;adj[ki].add(ni)
    reachable={0};frontier=[0]
    while frontier:
        for j in adj[frontier.pop()]-reachable:reachable.add(j);frontier.append(j)
    assert len(reachable)==len(keys);audit=replay(case['units'],alphabet,model,case['search_result']);best=max(values);found=frac(case['search_result']['best_retained_exact_score']);assert best==frac(case['exhaustive_best']);success=found==best;assert success==case['heuristic_found_exhaustive_best'];totals['keys']+=len(keys);totals['all_possible_moves']+=expected_edges;totals['search_proposals']+=audit['proposal_count'];totals['exact_optimum_found_cases']+=int(success);totals['missed_optimum_cases']+=int(not success)
    if not success:misses.append(dict(case=case['case'],best_retained_score=case['search_result']['best_retained_exact_score'],exhaustive_best=case['exhaustive_best']))
    audits.append(dict(case=case['case'],all_training_counts_maps_moves_graph_and_search_replay_verified=True,keys=len(keys),moves=expected_edges,proposals=audit['proposal_count'],found_exhaustive_optimum=success))
summary=load('results/E696/v1/QUALIFICATION/summary.json')
for k,v in totals.items():assert summary[k]==v
out=Path('results/E696/v1/AUDIT');out.mkdir(parents=True,exist_ok=False);dump(out/'all_case_audits.json',audits);dump(out/'preserved_heuristic_misses.json',misses);dump(out/'summary.json',dict(all_complete=True,cases=len(cases),**totals,maximum_independent_delta_discrepancy=maxerror,no_producer_search_factor_or_move_imports=True));print(load(out/'summary.json'))
