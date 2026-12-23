from pathlib import Path
from fractions import Fraction as F
import sys,time,gzip,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
reg=load('data/metadata/E392_preregistration.json');verify_bindings(reg['bindings']);check_guard('E392_local_support_producer_v1');start=time.perf_counter();R=Path('results/E392/v1');assert load(R/'fixtures.json')==dict(tests=8,failures=0,errors=0);summ=[];total=0
for t in reg['thresholds']:
    old=load(f'results/E391/v1/interval_graph_t{t}.json')['read'];w,h=old['size'];edges=old['graph']['ordered_edges'];assert old['graph']['status']=='COMPLETE'
    def fixed(seed,reverse=False):
        out=set(seed)
        while True:
            new=out|{a if reverse else b for a,b,k in edges if (b if reverse else a) in out}
            if new==out:return sorted(out)
            out=new
    reach=fixed([0]);rev=fixed([w]);states={(0,())};stack=[(0,())]
    while stack:
        node,emission=stack.pop()
        for a,b,k in edges:
            if a!=node:continue
            nxt=emission if k is None else emission+(k,)
            if list(nxt)!=reg['target'][:len(nxt)] or len(nxt)>len(reg['target']):continue
            state=(b,nxt)
            if state not in states:states.add(state);stack.append(state)
    diag=dict(reachable_nodes=reach,reverse_reachable_nodes=rev,greatest_reachable_column=max(reach),reachable_dead_ends=[x for x in reach if x!=w and all(a!=x for a,b,k in edges)],target_states=[list(s) for s in sorted((x,len(e)) for x,e in states)],complete_target_state_reachable=(w,tuple(reg['target'])) in states)
    with gzip.open(f'results/E391/v1/all_patterns_t{t}.jsonl.gz','rt',encoding='utf8') as f:pats=[json.loads(s) for s in f]
    labels=list(pats[0]['scores']);ext={}
    for k in labels:
        ranked=sorted([(F(*p['scores'][k]),p['id']) for p in pats],reverse=True);maximum=ranked[0][0];ids=sorted(i for v,i in ranked if v==maximum);acceptids={p['id'] for p in pats if p['decision']['accepted_label']==k};accepted=sorted(s for s in old['intervals'] if s[2] in acceptids)
        ext[k]=dict(maximum_score=[maximum.numerator,maximum.denominator],maximizing_pattern_ids=ids,maximizing_intervals=sorted(s for s in old['intervals'] if s[2] in ids),accepted_intervals=accepted,accepted_interval_count=len(accepted))
        if k in reg['target']:
            ranked=sorted([(F(*p['scores'][k])-max(F(*v) for j,v in p['scores'].items() if j!=k),p['id']) for p in pats],reverse=True);m=ranked[0][0];ids=sorted(i for v,i in ranked if v==m);ext[k].update(maximum_margin=[m.numerator,m.denominator],margin_maximizing_pattern_ids=ids,margin_maximizing_intervals=sorted(s for s in old['intervals'] if s[2] in ids))
    es=[e for e in edges if e[2] is not None];assert load(R/f'diagnosis_t{t}.json')==dict(threshold=t,size=old['size'],accepted_letter_edges=es,reachability=diag,per_identity=ext,not_a_decoder_or_isolated_cause=True)
    summ.append(dict(threshold=t,accepted_letter_edges=len(es),required_identity_interval_counts={k:ext[k]['accepted_interval_count'] for k in reg['target']},greatest_reachable_column=diag['greatest_reachable_column'],width=w,complete_target_state_reachable=diag['complete_target_state_reachable']));total+=len(pats);assert time.perf_counter()-start<reg['seconds_cap']
assert load(R/'summary.json')['thresholds']==summ;pred=dict(D1='PASS',D2='PASS' if all(sum(v>0 for v in s['required_identity_interval_counts'].values())<4 for s in summ) else 'FAIL',D3='PASS' if not any(s['complete_target_state_reachable'] for s in summ) else 'FAIL');old=load(R/'predictions.json');assert all(old[k]==v for k,v in pred.items() if k!='D1');dump(R/'independent_validation.json',dict(status='pass',all_patterns=total,all_thresholds=3,final_predictions=pred,independent_set_fixed_points_partial_path_states_and_sorted_extrema=True,no_production_diagnostic_import=True,seconds=time.perf_counter()-start));print(dict(status='pass',predictions=pred,seconds=time.perf_counter()-start))
