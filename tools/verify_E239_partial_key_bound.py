from pathlib import Path
from fractions import Fraction as F
from itertools import product,permutations
from collections import Counter
import sys,time,subprocess
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.run_E211_context_graph import serialize
O=Path('results/E239/v1');reg=load('data/metadata/E239_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'validation.json').exists();begin=time.perf_counter()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_partial_channel_key_bound','tests.test_compiled_channel_key','tests.test_sparse_trigram_channel_graph','tests.test_trigram_channel_graph'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 83 tests' in q.stderr,(q.stdout,q.stderr)
BOOK={'x':['a','b'],'y':['c'],'xx':['aa','b'],'xy':['ac']};alphabet='abc';keys=list(permutations(range(3)));ps=[]
for p in product((None,0,1,2),repeat=3):
    v=[x for x in p if x is not None]
    if len(v)==len(set(v)):ps.append(p)
assert len(ps)==34;edges=[]
for p in ps:
    for i,v in enumerate(p):
        if v is not None:continue
        for t in range(3):
            if t not in p:r=list(p);r[i]=t;edges.append((p,tuple(r)))
assert len(edges)==63
catalog={};path_catalog={};factor_catalog={}
def components(text):
    if text not in catalog:catalog[text]=[()] if not text else [(plain,)+tail for glyph,values in BOOK.items() if text.startswith(glyph) for plain in values for tail in components(text[len(glyph):])]
    return catalog[text]
def paths(tokens,rate):
    k=(tuple(tokens),rate)
    if k not in path_catalog:
        out=[]
        for groups in product(*(components(t) for t in tokens)):
            parts=[p for group in groups for p in group];w=F(1)
            if parts:
                for j,p in enumerate(parts):w*=((F(1) if j==len(parts)-1 else F(17,36)) if len(p)==1 else F(19,36))
                w*=rate**(len(parts)-len(tokens))*(1-rate)**(len(tokens)-1)
            if w:out.append((''.join(parts),w))
        path_catalog[k]=out
    return path_catalog[k]
def weight(name,letters):
    idx=[alphabet.index(a) for a in letters]
    if name=='uniform':return F(1)
    if name=='c_favored':idx=[2-i for i in idx]
    if len(idx)==1:return (F(2),F(1),F(1,2))[idx[0]]
    if len(idx)==2:i,j=idx;return F(((i+1)*(j+2))%7+1,8)
    i,j,k=idx;return F(((i+2)*(j+3)*(k+5))%19+1,25)
def local_max(term,partial,name):
    fixed=tuple((a,partial[alphabet.index(a)]) for a in sorted(set(term)));k=(term,fixed,name)
    if k not in factor_catalog:
        roles=sorted(set(term));possible=[]
        for assignments in permutations(range(3),len(roles)):
            mapping=dict(zip(roles,assignments))
            if any(v is not None and mapping[a]!=v for a,v in fixed):continue
            possible.append(weight(name,tuple(alphabet[mapping[a]] for a in term)))
        factor_catalog[k]=max(possible)
    return factor_catalog[k]
def literal_bound(streams,rate,order,name,p):
    records=[];joint_mass=joint_best=F(1);count=0
    for tokens in streams:
        weights=[]
        for plain,channel in paths(tokens,rate):
            w=channel
            for i in range(len(plain)):w*=local_max(plain[max(0,i-order+1):i+1],p,name)
            weights.append(w);count+=1
        mass=sum(weights,F(0));best=max(weights,default=F(0));records.append(dict(total_mass=mass,best_path_product=best));joint_mass*=mass;joint_best*=best
    return dict(partial_key=list(p),records=records,total_mass=joint_mass,best_path_product=joint_best),count
def independent_search(bounds,scores,objective,width,cap):
    key=[0,1,2];lower=scores[tuple(key)];root=[None]*3;frontier=[(root,bounds[tuple(root)][objective])];evaluated=1;discard=F(0);trace=[];termination='complete_or_dominated'
    for depth,position in enumerate(range(3)):
        active=[(p,u) for p,u in frontier if u>lower]
        if not active:frontier=[];break
        required=len(active)*(3-depth)
        if evaluated+required>cap:frontier=active;termination='cap_before_layer';break
        candidates=[]
        for p,u in active:
            for target in range(3):
                if target in p:continue
                child=list(p);child[position]=target;s=bounds[tuple(child)][objective];evaluated+=1;assert s<=u
                if depth==2:
                    if s>lower or s==lower and tuple(child)<tuple(key):key=child;lower=s
                else:candidates.append((child,s))
        candidates=[(p,u) for p,u in candidates if u>lower];candidates.sort(key=lambda z:(-z[1],tuple(-1 if v is None else v for v in z[0])))
        for p,u in candidates[width:]:discard=max(discard,u)
        frontier=candidates[:width];trace.append(dict(depth=depth+1,required=required,evaluated=evaluated,incumbent_key=list(key),lower_bound=lower,discarded_upper_bound=discard,frontier=[dict(partial_key=p,upper_bound=u) for p,u in frontier]))
    remaining=max((u for p,u in frontier),default=F(0));upper=max(lower,remaining,discard)
    return dict(key=key,objective=objective,lower_bound=lower,upper_bound=upper,global_score_certified=upper==lower,discarded_upper_bound=discard,frontier_upper_bound=remaining,evaluated_nodes=evaluated,width=width,cap=cap,assignment_order=[0,1,2],termination=termination,trace=trace,certificate_scope='chosen graph score only; no lex-minimum, unique key, recovered message or historical cipher claim')
instances=records=literal_paths=completion_checks=refinements=leaf_checks=searches=0;counts=Counter();root_strict=Counter();gates={name:True for name in ('literal_bounds','completion_envelopes','refinement_monotonicity','full_key_equality','independent_search_traces','honest_global_intervals','wide_search_certified')}
for file in sorted(Path('results/E229/v1/units').glob('*.json')):
    old=load(file);z=load(O/'units'/file.name);assert z['index']==old['index']==instances;assert len(z['bounds'])==34 and len(z['searches'])==6;bounds={}
    for p,row in zip(ps,z['bounds']):
        expected,n=literal_bound(old['streams'],F(*old['rate']),old['order'],old['profile'],p);assert row==serialize(expected);bounds[p]=expected;records+=1;literal_paths+=n
    for objective in ('total_mass','best_path_product'):
        scores={tuple(e['key']):F(*e[objective]) for e in old['key_evaluations']};globalbest=max(scores.values());root_strict[f'{old["order"]}|{objective}']+=bounds[(None,)*3][objective]>globalbest
        for p in ps:
            for k in keys:
                if all(v is None or v==w for v,w in zip(p,k)):assert bounds[p][objective]>=scores[k];completion_checks+=1
        for p,r in edges:assert bounds[p][objective]>=bounds[r][objective];refinements+=1
        for k in keys:assert bounds[k][objective]==scores[k];leaf_checks+=1
        for width,cap in ((6,64),(1,64),(6,1)):
            expected=independent_search(bounds,scores,objective,width,cap);i=(0 if objective=='total_mass' else 3)+((6,64),(1,64),(6,1)).index((width,cap));assert z['searches'][i]==serialize(expected)
            assert expected['lower_bound']==scores[tuple(expected['key'])] and expected['lower_bound']<=globalbest<=expected['upper_bound']
            if expected['global_score_certified']:assert expected['lower_bound']==globalbest
            if width==6 and cap==64:assert expected['global_score_certified']
            tag=f'{old["order"]}|{objective}|width{width}|cap{cap}';counts[tag+'|certified']+=expected['global_score_certified'];counts[tag+'|global_gap']+=expected['lower_bound']<globalbest;counts[tag+'|uncertified_global']+=not expected['global_score_certified'] and expected['lower_bound']==globalbest;counts[tag+'|cap_stop']+=expected['termination']=='cap_before_layer';searches+=1
    instances+=1
    if instances%100==0:dump(O/'audit_progress.json',dict(instances=instances,literal_bound_records=records,literal_paths=literal_paths,seconds=time.perf_counter()-begin));print(load(O/'audit_progress.json'),flush=True)
    if time.perf_counter()-begin>1200:dump(O/'audit_incomplete.json',dict(instances=instances,gates_not_scored=True));sys.exit(2)
assert (instances,records,completion_checks,refinements,leaf_checks,searches)==(2070,70380,198720,260820,24840,12420)
summary=dict(gates=gates,joint_mathematical_qualification=all(gates.values()),instances=instances,bound_records=records,positive_literal_paths=literal_paths,compatible_completion_objective_checks=completion_checks,refinement_edges=refinements//2,refinement_objective_checks=refinements,full_key_objective_checks=leaf_checks,searches=searches,search_counts=dict(counts),root_strict_relaxation_counts=dict(root_strict),certificate_is_score_only=True,no_source_or_native_text=True)
prior=prior_checks();dump(O/'summary.json',summary);dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=83,new_bound_or_graph_implementation_imported=False,literal_bound_records=records,positive_literal_paths=literal_paths,independent_searches=searches,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(summary)
