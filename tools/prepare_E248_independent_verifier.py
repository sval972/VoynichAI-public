"""Freeze a separate literal expected-value verifier; preserve all E239 files."""
from pathlib import Path
v=Path('tools/verify_E239_partial_key_bound.py').read_text(encoding='utf-8')
v=v.replace("O=Path('results/E239/v1');reg=load('data/metadata/E239_preregistration.json')","O=Path('results/E248/v1');reg=load('data/metadata/E248_preregistration.json')")
v=v.replace('load,dump,sha,prior_checks','load,dump,sha,prior_checks,readgz')
v=v.replace("'tests.test_partial_channel_key_bound'","'tests.test_available_channel_key_bound','tests.test_compiled_length_channel_key','tests.test_partial_channel_key_bound'").replace('Ran 83 tests','Ran 128 tests')
a=v.index('def local_max(');b=v.index('def literal_bound(',a);legacy=v[a:b].replace('def local_max(','def legacy_local_max(')
globalmax='''def local_max(term,partial,name):
    k=('global',term,tuple(partial),name)
    if k not in factor_catalog:
        candidates=[weight(name,tuple(alphabet[full[alphabet.index(a)]] for a in term)) for full in keys if all(v is None or v==t for v,t in zip(partial,full))]
        factor_catalog[k]=max(candidates)
    return factor_catalog[k]

'''
v=v[:a]+legacy+globalmax+v[b:]
v=v.replace('def literal_bound(streams,rate,order,name,p):','def literal_bound(streams,rate,order,name,p,L=None,legacy=False):')
v=v.replace('    for tokens in streams:\n        weights=[]','    for message_index,tokens in enumerate(streams):\n        weights=[]').replace('        for plain,channel in paths(tokens,rate):\n            w=channel','        for plain,channel in paths(tokens,rate):\n            if L is not None and len(plain)!=L[message_index]:continue\n            w=channel').replace('w*=local_max(plain[max(0,i-order+1):i+1],p,name)','w*=(legacy_local_max if legacy else local_max)(plain[max(0,i-order+1):i+1],p,name)')
a=v.index('instances=records=literal_paths=');v=v[:a]+'''instances=records=literal_paths=completion_checks=refinements=leaf_checks=searches=variants=length_vectors=0;counts=Counter();strict_tightening=Counter()
for file in sorted(Path('results/E229/v1/units').glob('*.json')):
    old=load(file);z=readgz(O/'units'/f"{old['index']:04d}.jsonl.gz")[0];prev=readgz(Path('results/E245/v1/units')/f"{old['index']:04d}.jsonl.gz")[0];assert z['index']==old['index']==instances and z['fixed_search_lengths']==prev['fixed_search_lengths'];assert [r['lengths'] for r in z['length_vectors']]==[r['lengths'] for r in prev['length_vectors']]
    configurations=[(None,z['unrestricted']['bounds'],old['key_evaluations'],z['unrestricted']['searches'])]+[(r['lengths'],r['bounds'],p['evaluations'],z['supplied_length_searches'] if r['lengths']==prev['fixed_search_lengths'] else None) for r,p in zip(z['length_vectors'],prev['length_vectors'])]
    for L,saved,evaluations,saved_search in configurations:
        assert len(saved)==34;bounds={};scope='unrestricted' if L is None else 'supplied_length'
        for p,row in zip(ps,saved):
            expected,n=literal_bound(old['streams'],F(*old['rate']),old['order'],old['profile'],p,L);legacy,_=literal_bound(old['streams'],F(*old['rate']),old['order'],old['profile'],p,L,True);assert row==serialize(expected);bounds[p]=expected;records+=1;literal_paths+=n
            for objective in ('total_mass','best_path_product'):assert expected[objective]<=legacy[objective];strict_tightening[scope+'|'+objective]+=expected[objective]<legacy[objective]
        for objective in ('total_mass','best_path_product'):
            scores={tuple(e['key']):F(*e[objective]) for e in evaluations};globalbest=max(scores.values())
            for p in ps:
                for k in keys:
                    if all(v is None or v==w for v,w in zip(p,k)):assert bounds[p][objective]>=scores[k];completion_checks+=1
            for p,r in edges:assert bounds[p][objective]>=bounds[r][objective];refinements+=1
            for k in keys:assert bounds[k][objective]==scores[k];leaf_checks+=1
            if saved_search is not None:
                assert len(saved_search)==6
                for width,cap in ((6,64),(1,64),(6,1)):
                    expected=independent_search(bounds,scores,objective,width,cap);i=(0 if objective=='total_mass' else 3)+((6,64),(1,64),(6,1)).index((width,cap));assert saved_search[i]==serialize(expected);assert expected['lower_bound']==scores[tuple(expected['key'])] and expected['lower_bound']<=globalbest<=expected['upper_bound']
                    if expected['global_score_certified']:assert expected['lower_bound']==globalbest
                    if width==6 and cap==64:assert expected['global_score_certified']
                    tag=f'{scope}|{old["order"]}|{objective}|width{width}|cap{cap}';counts[tag+'|certified']+=expected['global_score_certified'];counts[tag+'|global_gap']+=expected['lower_bound']<globalbest;counts[tag+'|uncertified_global']+=not expected['global_score_certified'] and expected['lower_bound']==globalbest;counts[tag+'|cap_stop']+=expected['termination']=='cap_before_layer';searches+=1
        variants+=1;length_vectors+=L is not None
    instances+=1
    if instances%100==0:dump(O/'audit_progress.json',dict(instances=instances,graph_variants=variants,literal_bound_records=records,literal_paths=literal_paths,seconds=time.perf_counter()-begin));print(load(O/'audit_progress.json'),flush=True)
    if time.perf_counter()-begin>1800:dump(O/'audit_incomplete.json',dict(instances=instances,gates_not_scored=True));sys.exit(2)
assert (instances,variants,length_vectors,records,completion_checks,refinements,leaf_checks,searches)==(2070,23850,21780,810900,2289600,3005100,286200,24840)
prior=prior_checks();gates=dict(all_literal_bounds_exact=True,compatible_completion_envelopes=True,refinement_monotonicity=True,full_key_unrestricted_and_length_equality=True,no_greater_than_old_local_relaxation_same_paths=True,all_independent_search_traces_exact=True,honest_intervals_and_all_wide_certificates=True,input_scope_and_old_seals_exact=True)
summary=dict(gates=gates,joint_mathematical_qualification=all(gates.values()),instances=2070,graph_variants=variants,length_vectors=length_vectors,bound_records=records,positive_literal_path_checks=literal_paths,compatible_completion_objective_checks=completion_checks,refinement_objective_checks=refinements,full_key_objective_checks=leaf_checks,searches=searches,search_counts=dict(counts),strict_tightening_counts=dict(strict_tightening),certificate_is_score_only=True,no_runtime_pruning_or_native_claim=True,no_source_or_native=True);dump(O/'summary.json',summary);dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=128,new_bound_or_graph_implementation_imported_for_expected_values=False,literal_bound_records=records,positive_literal_path_checks=literal_paths,independent_searches=searches,all_evaluations_completion_refinement_leaf_comparison_exact=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(summary)
'''
p=Path('tools/verify_E248_available_key_bound.py');assert not p.exists();p.write_text(v,encoding='utf-8');print(dict(status='independent_verifier_created',no_exhaustive_outputs=True))
