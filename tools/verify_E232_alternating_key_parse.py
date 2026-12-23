from pathlib import Path
from fractions import Fraction as F
from itertools import permutations,combinations
from collections import Counter
import sys,time,subprocess
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.run_E211_context_graph import serialize
O=Path('results/E232/v1');reg=load('data/metadata/E232_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'validation.json').exists();begin=time.perf_counter()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_alternating_channel_key','tests.test_compiled_channel_key','tests.test_exact_ngram_key'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 62 tests' in q.stderr,(q.stdout,q.stderr)
# Literal per-position context scores and sealed exhaustive path references,
# no ExactNgramKey/compiled/parser/alternating scoring or search imports.
def weights(name):
    rev=name=='c_favored';start=dict(zip('abc',(F(1),)*3 if name=='uniform' else (F(1,2),F(1),F(2)) if rev else (F(2),F(1),F(1,2))));pair={};tri={}
    for a in 'abc':
        for b in 'abc':
            i='abc'.index(a);j='abc'.index(b)
            if rev:i,j=2-i,2-j
            pair[a,b]=F(1) if name=='uniform' else F(((i+1)*(j+2))%7+1,8)
            for c in 'abc':
                k='abc'.index(c)
                if rev:k=2-k
                tri[a,b,c]=F(1) if name=='uniform' else F(((i+2)*(j+3)*(k+5))%19+1,25)
    return start,pair,tri
def context(base,key,order,W):
    score=F(1);start,pair,tri=W
    for s in base:
        text=''.join('abc'[key[i]] for i in s)
        for j,a in enumerate(text):score*=start[a] if not j else pair[text[j-1],a] if order==2 or j==1 else tri[text[j-2],text[j-1],a]
    return score
trajectorypoints=proposals=0;zero=0;gap=Counter();premature=Counter();reparsegains=0;fullneigh=0;certificates=[]
def oracle(old,initial):
    global trajectorypoints,proposals,zero,reparsegains,fullneigh
    E={tuple(e['key']):e for e in old['key_evaluations']};W=weights(old['profile']);order=old['order'];key=tuple(initial)
    def point(key):
        e=E[key];score=F(*e['best_path_product']);texts=[r['selected_plaintext'] for r in e['records']]
        if not e['joint_paths']:return dict(key=list(key),score=score,selected_plaintexts=texts,base_streams=None,context_score=None,channel_factor=None)
        inverse=[None]*3
        for a,b in enumerate(key):inverse[b]=a
        base=[[inverse['abc'.index(a)] for a in s] for s in texts];c=context(base,key,order,W)
        return dict(key=list(key),score=score,selected_plaintexts=texts,base_streams=base,context_score=c,channel_factor=score/c)
    p=point(key);p.update(pair=None,previous_fixed_ratio=None if not p['score'] else F(1),previous_frozen_candidate_score=None,full_score_ratio=None,reparse_gain=None);ts=[p];pc=0;seen={key}
    for step in range(21):
        if not E[key]['joint_paths']:
            zero+=1;converged=None;reason='unreadable';unreadable=True;break
        best=p['score'];chosen=None;chosenpair=None
        for a,b in combinations(range(3),2):
            k=list(key);k[a],k[b]=k[b],k[a];k=tuple(k);candidate=p['channel_factor']*context(p['base_streams'],k,order,W);pc+=1
            assert F(*E[k]['best_path_product'])>=candidate
            if candidate>best:best=candidate;chosen=k;chosenpair=[a,b]
        if chosen is None:converged=True;reason='conditional_optimum';unreadable=False;break
        if step==20:raise AssertionError('six-key strict score sequence cannot reach20')
        previous=p;key=chosen;assert key not in seen;seen.add(key);p=point(key);assert p['score']>=best>previous['score'];ratio=best/previous['score'];p.update(pair=chosenpair,previous_fixed_ratio=ratio,previous_frozen_candidate_score=best,full_score_ratio=p['score']/previous['score'],reparse_gain=p['score']/best);reparsegains+=p['reparse_gain']>1;ts.append(p)
    trajectorypoints+=len(ts);proposals+=pc;score=p['score'];globalbest=max(F(*e['best_path_product']) for e in E.values());neighbors=[]
    for a,b in combinations(range(3),2):
        k=list(key);k[a],k[b]=k[b],k[a];neighbors.append(F(*E[tuple(k)]['best_path_product']));fullneigh+=1
    improving=sum(s>score for s in neighbors);gap[str(order)]+=score<globalbest;premature[str(order)]+=bool(converged) and improving>0
    return dict(key=list(key),score=score,trajectory=ts,conditional_converged=converged,stop_reason=reason,zero_unreadable=unreadable,conditional_proposals=pc,objective='best_path_product'),dict(index=old['index'],initial=list(initial),order=order,full_improving_final_neighbors=improving,endpoint_global_gap=score<globalbest,conditional_stop=converged,zero_unreadable=unreadable)
files=sorted(Path('results/E229/v1/units').glob('*.json'));assert len(files)==2070
for index,file in enumerate(files):
    old=load(file);new=load(O/'units'/file.name);assert new['index']==old['index'];expected=[]
    for initial in permutations(range(3)):
        trial,certificate=oracle(old,initial);expected.append(trial);certificates.append(certificate)
    assert serialize(expected)==new['searches'],index
    if index%100==0:dump(O/'audit_progress.json',dict(instances=index+1,seconds=time.perf_counter()-begin))
    if time.perf_counter()-begin>1200:dump(O/'audit_incomplete.json',dict(instances=index+1,gates_not_scored=True));sys.exit(2)
assert len(certificates)==12420 and fullneigh==37260
gg=dict(all_independent_fixedreading_scores_choices=True,all_inverse_context_channel_factors=True,all_monotone_reparse_envelopes=True,all_trajectories_endpoints_exact=True,conditional_vs_full_global_certificates=True,zero_empty_tie_cap_fixtures=True)
prior=prior_checks();dump(O/'endpoint_certificates.json',certificates);dump(O/'summary.json',dict(gates=gg,joint_alternating_qualification=all(gg.values()),instances=2070,searches=12420,independent_trajectory_points=trajectorypoints,independent_conditional_proposals=proposals,full_final_neighbors=fullneigh,zero_unreadable_searches=zero,global_gaps_by_order=dict(gap),conditional_stops_with_full_improvement_by_order=dict(premature),accepted_steps_with_strict_reparse_gain=reparsegains,conditional_not_full_neighborhood_convergence=True,no_keyrecovery_or_native_claim=True))
dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=62,production_scoring_or_search_imported=False,independent_per_position_context_scores_and_choices=True,old_independent_fullpath_references='E229',independent_full_final_neighbors=fullneigh,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(load(O/'summary.json'))
