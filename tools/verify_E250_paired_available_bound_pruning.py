from pathlib import Path
from fractions import Fraction as F
from itertools import permutations,product
from collections import defaultdict
import sys,time,subprocess
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,savegz,readgz,prior_checks
from tools.run_E211_context_graph import serialize
from tools.E244_literal_forward_oracle import literal_edges
from src.statistics.sparse_trigram_channel_graph import SparseTrigramChannelGraph
O=Path('results/E250/v1');reg=load('data/metadata/E250_preregistration.json');begin=time.perf_counter()
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'validation.json').exists();q=subprocess.run([sys.executable,'-m','unittest','tests.test_available_channel_key_bound','tests.test_partial_channel_key_bound','tests.test_compiled_channel_key','tests.test_compiled_length_channel_key','tests.test_sparse_trigram_channel_graph','tests.test_trigram_channel_graph','tests.test_E240_three_cycle_helpers'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 140 tests' in q.stderr,(q.stdout,q.stderr)
letters=load('results/E218/v1/letters.json');rank={a:i for i,a in enumerate(letters)};export=load('results/E221/v1/context_weights.json');missing=load(O/'old_pruned_score_completion.json');timings=load(O/'timings.json');assert len(missing)==1;checks=groups_checked=candidates_checked=0;summary_rows=[]

def local_relaxation_table(W):
    table={}
    for term,w in W.items():
        roles=list(dict.fromkeys(term));pattern=tuple(roles.index(a) for a in term)
        for retained in product((0,1),repeat=len(roles)):
            signature=(pattern,tuple(a if kept else None for a,kept in zip(roles,retained)));table[signature]=max(table.get(signature,F(0)),w)
    return table

def independent_bound(nodes,W,p,completion_keys,legacy_table=None):
    factors={};records=[];joint_mass=joint_best=F(1)
    def step(h,plain):
        weight=F(1)
        for a in plain:
            term=tuple(rank[c] for c in (h+a)[-3:])
            if term not in factors:
                if legacy_table is None:factors[term]=max(W[tuple(letters[k[i]] for i in term)] for k in completion_keys)
                else:
                    roles=list(dict.fromkeys(term));pattern=tuple(roles.index(a) for a in term);fixed=tuple(letters[p[i]] if p[i] is not None else None for i in roles);factors[term]=legacy_table[pattern,fixed]
            weight*=factors[term];h=(h+a)[-2:]
        return weight,h
    for edges,n in nodes:
        dp=[{} for _ in edges];dp[0]['']=(F(1),F(1))
        for i in range(n):
            for h,(mass,best) in dp[i].items():
                for end,plain,ch in edges[i]:
                    factor,last=step(h,plain);factor*=ch;om,ob=dp[end].get(last,(F(0),F(0)));dp[end][last]=(om+mass*factor,max(ob,best*factor))
        mass=sum((v[0] for v in dp[n].values()),F(0));best=max((v[1] for v in dp[n].values()),default=F(0));records.append(dict(total_mass=mass,best_path_product=best));joint_mass*=mass;joint_best*=best
    return dict(partial_key=p,records=records,total_mass=joint_mass,best_path_product=joint_best)

for case in load('results/E240/v1/cases.json'):
    index=case['request_index'];key=case['initial_key'];baseline=F(*case['baseline_score']);W={tuple(letters[i] for i in z['term']):F(*z['weight']) for z in export[case['model']]['3']};oldrows=[r for f in sorted(Path('results/E240/v1/units').glob(f'{index:02d}_*.json')) for r in load(f)];sources=defaultdict(list);scores={tuple(key):baseline}
    for row in oldrows:
        sources[tuple(row['move']['indices'])].append(row)
        if row['full_score'] is not None:scores[tuple(row['key'])]=F(*row['full_score'])
        else:
            renamed={g:[''.join(letters[row['key'][rank[a]]] for a in p) for p in ps] for g,ps in case['book'].items()};g=SparseTrigramChannelGraph(renamed,{p[0]:v for p,v in W.items() if len(p)==1},{p:v for p,v in W.items() if len(p)==2},F(3,100),{p:v for p,v in W.items() if len(p)==3});s=F(1)
            for tokens in case['streams']:r=g.parse(tokens);s*=r['best_path_weight'] if r['paths'] else 0
            assert dict(request_index=index,move_index=row['move_index'],key=row['key'],full_score=serialize(s))==missing[0];scores[tuple(row['key'])]=s
    nodes=[literal_edges(case['book'],tokens,F(3,100)) for tokens in case['streams']];legacy_table=local_relaxation_table(W);saved=[r for f in sorted((O/'groups').glob(f'{index:02d}_*.jsonl.gz')) for r in readgz(f)];assert len(saved)==len(sources)==2024;by_move={}
    for j,((positions,items),r) in enumerate(zip(sources.items(),saved)):
        p=list(key)
        for i in positions:p[i]=None
        targets=sorted(set(range(23))-{v for v in p if v is not None});completions=[]
        for assignment in permutations(targets):
            k=list(p)
            for i,v in zip(positions,assignment):k[i]=v
            completions.append(k)
        expected=independent_bound(nodes,W,p,completions);assert r['group_index']==j and r['positions']==list(positions) and r['partial_key']==p and r['move_indices']==[a['move_index'] for a in items] and r['new_bound']==serialize(expected)
        oldbound=r['old_bound'];assert oldbound==serialize(independent_bound(nodes,W,p,completions,legacy_table));assert all(row['upper_bound']==oldbound['best_path_product'] for row in items)
        for objective in ('total_mass','best_path_product'):assert expected[objective]<=F(*oldbound[objective])
        for k in completions:assert expected['best_path_product']>=scores[tuple(k)];checks+=1
        for a in items:by_move[a['move_index']]=expected['best_path_product']
        groups_checked+=1
        if (j+1)%128==0:dump(O/'audit_progress.json',dict(request_index=index,groups=j+1,total_groups=groups_checked,completion_score_checks=checks,seconds=time.perf_counter()-begin));print(load(O/'audit_progress.json'),flush=True)
        if time.perf_counter()-begin>3600:dump(O/'audit_incomplete.json',dict(request_index=index,groups=j+1,gates_not_scored=True));sys.exit(2)
    decisions=readgz(O/'decisions'/f'{index:02d}.jsonl.gz');assert len(decisions)==3795;oldpruned=newpruned=0;oldbest=newbest=baseline;oldchoice=newchoice=None;kindcounts={kind:dict(candidates=0,old_pruned=0,new_pruned=0) for kind in ('swap','cycle')}
    for row,z in zip(oldrows,decisions):
        score=scores[tuple(row['key'])];skip=by_move[row['move_index']]<=baseline;assert z==dict(move_index=row['move_index'],move=row['move'],key=row['key'],partial_key=row['partial_key'],old_pruned=row['pruned'],pruned=skip,full_score=None if skip else serialize(score),certified_original_full_score=serialize(score));assert not skip or score<=baseline;oldpruned+=row['pruned'];newpruned+=skip;k=kindcounts[row['move']['kind']];k['candidates']+=1;k['old_pruned']+=row['pruned'];k['new_pruned']+=skip
        if score>oldbest or score==oldbest and score>baseline and tuple(row['key'])<tuple(oldchoice['key']):oldbest=score;oldchoice=row
        if not skip and(score>newbest or score==newbest and score>baseline and tuple(z['key'])<tuple(newchoice['key'])):newbest=score;newchoice=z
        candidates_checked+=1
    assert newpruned>=oldpruned and oldbest==newbest and(None if oldchoice is None else oldchoice['move_index'])==(None if newchoice is None else newchoice['move_index']);t=next(t for t in timings if t['request_index']==index);assert t['old_pruned']==oldpruned and t['new_pruned']==newpruned and t['chosen_move_index']==(None if newchoice is None else newchoice['move_index']);summary_rows.append(dict(request_index=index,language=case['model'],unique_groups=2024,candidates=3795,old_pruned=oldpruned,new_pruned=newpruned,pruned_fraction=newpruned/3795,kinds=kindcounts,old_bound_seconds=t['old_bound_seconds'],new_bound_seconds=t['new_bound_seconds'],new_to_old_bound_time=t['new_bound_seconds']/t['old_bound_seconds'],chosen_move_index=t['chosen_move_index'],choice_and_score_unchanged=True))
assert (groups_checked,candidates_checked,checks)==(4048,7590,22264);prior=prior_checks();gates=dict(old_bound_and_baseline_replay_exact=True,all4048_independent_literal_new_bounds_exact=True,all22264_compatible_completion_envelopes_exact=True,new_bounds_no_looser_than_old=True,all_prunes_safe_and_no_fewer_each=True,original_candidate_choice_and_score_exact=True,all_source_code_prior_seals_exact=True);predictions=dict(strict_pruning_increase_both_cases=all(r['new_pruned']>r['old_pruned'] for r in summary_rows),at_least_ten_percent_total_candidates_pruned=sum(r['new_pruned'] for r in summary_rows)*10>=7590,new_bound_time_no_more_than_twice_old=sum(r['new_bound_seconds'] for r in summary_rows)<=2*sum(r['old_bound_seconds'] for r in summary_rows));dump(O/'case_rows.json',summary_rows);dump(O/'summary.json',dict(integrity_gates=gates,joint_integrity_pass=all(gates.values()),practical_predictions=predictions,joint_practical_prediction_pass=all(predictions.values()),unique_groups=4048,candidates=7590,completion_score_checks=22264,old_pruned=sum(r['old_pruned'] for r in summary_rows),new_pruned=sum(r['new_pruned'] for r in summary_rows),original_neighborhood_objective_winner_unchanged=True,no_full_reparse_runtime_or_global_native_claim=True));dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=140,new_bound_or_compiled_graph_imported_for_expected_values=False,independent_literal_group_bounds=4048,compatible_completion_score_checks=22264,candidate_decisions=7590,old_missing_score_independently_reconstructed=1,source_and_selection_metrics_exact=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(load(O/'summary.json'))
