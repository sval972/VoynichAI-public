from pathlib import Path
from fractions import Fraction as F
from itertools import product,permutations,combinations
from collections import Counter
import sys,time,subprocess
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.run_E211_context_graph import serialize
O=Path('results/E229/v1');reg=load('data/metadata/E229_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'validation.json').exists();begin=time.perf_counter()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_joint_channel_key','tests.test_trigram_channel_graph'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 46 tests' in q.stderr,(q.stdout,q.stderr)
BOOK={'x':['a','b'],'y':['c'],'xx':['aa','b'],'xy':['ac']};keys=list(permutations(range(3)));small=[''.join(p) for n in range(1,3) for p in product('xy',repeat=n)];Q=[[]]+[[''.join(p)] for n in range(1,6) for p in product('xy',repeat=n)]+[[a,b] for a in small for b in small];requests=[[q] for q in Q]+[[a,b] for a in Q[:4] for b in Q[:4]];assert len(Q)==99 and len(requests)==115
catalog_cache={}
def components(text):
    if text not in catalog_cache:
        catalog_cache[text]=[()] if not text else [(p,)+rest for glyph,values in BOOK.items() if text.startswith(glyph) for p in values for rest in components(text[len(glyph):])]
    return catalog_cache[text]
paths_checked=0;graphrecords=0;trajectorypoints=0;proposals=0;instances=0;gap=Counter();ties=Counter();objective_disagreement=0;path_mass_difference=0;zero=0
def profile(name):
    reverse=name=='c_favored';start=dict(zip('abc',(F(1),)*3 if name=='uniform' else (F(1,2),F(1),F(2)) if reverse else (F(2),F(1),F(1,2))));pair={};triple={}
    for letters in product('abc',repeat=2):
        i,j=['abc'.index(a) for a in letters]
        if reverse:i,j=2-i,2-j
        pair[letters]=F(1) if name=='uniform' else F(((i+1)*(j+2))%7+1,8)
    for letters in product('abc',repeat=3):
        i,j,k=['abc'.index(a) for a in letters]
        if reverse:i,j,k=2-i,2-j,2-k
        triple[letters]=F(1) if name=='uniform' else F(((i+2)*(j+3)*(k+5))%19+1,25)
    return start,pair,triple
def oracle(tokens,key,order,start,pair,triple,rate):
    global paths_checked,graphrecords
    paths=[];rename=dict(zip('abc',('abc'[v] for v in key)))
    for groups in product(*(components(t) for t in tokens)):
        parts=[''.join(rename[a] for a in p) for group in groups for p in group];plain=''.join(parts);weight=F(1)
        for j,a in enumerate(plain):
            weight*=start[a] if not j else pair[plain[j-1],a] if order==2 or j==1 else triple[plain[j-2],plain[j-1],a]
        if parts:
            for j,p in enumerate(parts):weight*=((F(1) if j==len(parts)-1 else F(17,36)) if len(p)==1 else F(19,36))
            weight*=rate**(len(parts)-len(tokens))*(1-rate)**(len(tokens)-1)
        if weight:paths.append((plain,weight))
    paths_checked+=len(paths);graphrecords+=1;mass=sum((w for p,w in paths),F(0));best=max((w for p,w in paths),default=None);win=[p for p,w in paths if w==best];lo=min(win,default=None);hi=max(win,default=None);selected=sum((w for p,w in paths if p==lo),F(0))
    return dict(tokens=tokens,paths=len(paths),total_weight=mass,best_path_weight=best,best_paths=len(win),best_plaintext_minimum=lo,best_plaintext_maximum=hi,unique_best_plaintext=bool(paths) and lo==hi,selected_plaintext=lo,selected_stream_weight=selected,selected_stream_conditional_mass=selected/mass if paths else None)
def clean(r):return {k:v for k,v in r.items() if k!='score_scope'}
def independent_search(initial,scores,objective):
    global trajectorypoints,proposals
    key=tuple(initial);score=scores[key];trajectory=[dict(key=list(key),score=score,pair=None,ratio=None if not score else F(1))];pc=0
    for _ in range(20):
        choices=[]
        for pair in combinations(range(3),2):
            k=list(key);a,b=pair;k[a],k[b]=k[b],k[a];k=tuple(k);choices.append((scores[k],pair,k));pc+=1
        best=max(x[0] for x in choices)
        if best<=score:break
        chosen=min((x for x in choices if x[0]==best),key=lambda x:x[1]);old=score;score,pair,key=chosen;trajectory.append(dict(key=list(key),score=score,pair=list(pair),ratio=score/old if old else None))
    else:raise AssertionError('six-state strict search cannot need20steps')
    trajectorypoints+=len(trajectory);proposals+=pc
    return dict(key=list(key),score=score,trajectory=trajectory,converged=True,proposals=pc,objective=objective)
for order in (2,3):
    for name in ('uniform','a_favored','c_favored'):
        start,pair,triple=profile(name)
        for rate in (F(0),F(3,100),F(1)):
            for qi,streams in enumerate(requests):
                z=load(O/'units'/f'{instances:04d}.json');assert(z['index'],z['order'],z['profile'],z['rate'],z['request_index'],z['streams'])==(instances,order,name,serialize(rate),qi,streams);evaluations=[]
                for key in keys:
                    records=[oracle(tokens,key,order,start,pair,triple,rate) for tokens in streams];mass=F(1);best=F(1);paths=1
                    for r in records:mass*=r['total_weight'];best*=r['best_path_weight'] if r['paths'] else 0;paths*=r['paths']
                    evaluations.append(dict(key=list(key),records=records,total_mass=mass,best_path_product=best,joint_paths=paths))
                expected=serialize(evaluations);old=z['key_evaluations'];assert len(old)==6
                for a,b in zip(old,expected):
                    assert {k:v for k,v in a.items() if k!='records'}=={k:v for k,v in b.items() if k!='records'}
                    assert [clean(r) for r in a['records']]==b['records']
                assert len({r['joint_paths'] for r in evaluations})==1
                for e in evaluations:assert e['total_mass']>=e['best_path_product'];path_mass_difference+=e['total_mass']>e['best_path_product']
                winners={}
                for objective in ('total_mass','best_path_product'):
                    scores={tuple(e['key']):e[objective] for e in evaluations};globalbest=max(scores.values());winning=[list(k) for k in keys if scores[k]==globalbest];winners[objective]={tuple(k) for k in winning};assert z['global_optima'][objective]==serialize(dict(score=globalbest,keys=winning));trials=[independent_search(k,scores,objective) for k in keys];assert z['searches'][objective]==serialize(trials)
                    gap[f'{order}|{objective}']+=sum(t['score']<globalbest for t in trials);ties[f'{order}|{objective}']+=len(winning)>1
                    if not globalbest:zero+=1
                objective_disagreement+=winners['total_mass']!=winners['best_path_product'];instances+=1
                if instances%100==0:dump(O/'audit_progress.json',dict(instances=instances,positive_paths=paths_checked,seconds=time.perf_counter()-begin));print(load(O/'audit_progress.json'),flush=True)
                if time.perf_counter()-begin>1200:dump(O/'audit_incomplete.json',dict(instances=instances,gates_not_scored=True));sys.exit(2)
assert instances==2070;execution=load(O/'execution.json');assert execution['proposal_evaluations']==proposals
gg=dict(all_literal_key_parse_fields=True,independent_swap_trajectories=True,shape_invariance=True,stream_reset_and_empty_fixtures=True,zero_and_tie_retention=True,mass_bestpath_distinction=True)
prior=prior_checks();dump(O/'summary.json',dict(gates=gg,joint_mathematical_qualification=all(gg.values()),instances=2070,key_evaluations=12420,searches=24840,positive_paths_enumerated=paths_checked,literal_graph_records=graphrecords,independent_trajectory_points=trajectorypoints,proposal_evaluations=proposals,single_start_global_gaps=dict(gap),tied_global_sets=dict(ties),mass_vs_best_winner_set_disagreement_instances=objective_disagreement,evaluations_total_mass_above_best_product=path_mass_difference,zero_objective_instances=zero,all_key_starts_exhaustive_not_practical_recovery=True,no_truth_language_native_claim=True))
dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=46,production_key_or_graph_imported=False,independent_literal_graph_records=graphrecords,positive_paths_enumerated=paths_checked,independent_trajectories=24840,independent_trajectory_points=trajectorypoints,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(load(O/'summary.json'))
