from pathlib import Path
import sys,time,itertools
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E410_forward_checks import validate_solution,validate_root
verify_bindings(load('data/metadata/E412_audit_freeze_v1.json')['bindings']);reg=load('data/metadata/E412_preregistration.json');verify_bindings(reg['bindings']);R=Path('results/E412/v1');start=time.perf_counter();voc=load('results/E377/v1/fitting_vocabularies.json');records=load(R/'all_run_summaries.json');assert len(records)==12;selected=load('results/E378/v1/selected_source_nodes.json');assert [z['rank']['token'] for z in selected]==reg['queries'];references=load(R/'native_input_references.json');assert references['queries']==reg['queries'] and references['sha256']==sha(references['selected_source_nodes_path']) and references['witness_sha256']==sha(references['witness_references_path']) and references['all6_required'] and references['no_new_image_or_protected_research_values']
count=0;answers=0;roots=0;nesting=[];table=[]
for view,types in zip(reg['views'],reg['source_types']):
    words={z['word'] for z in voc[view]};assert len(words)==types;previous=None
    for maximum in [1,2,3]:
        rid=view+'_max_'+str(maximum);saved=readgz(R/(rid+'.jsonl.gz'))[0];result=saved['output']['result'];account=saved['output']['resource_accounting'];assert saved['run_id']==rid and saved['view']==view and saved['maximum']==maximum and result['queries']==reg['queries'] and result['dictionary_types']==types and result['maximum_unit_length']==maximum
        assert account['root_visits']<=1000000 and account['compatibility_intersections']<=10000000 and result['nodes']<=500000 and result['solution_count_found']<=50000
        for query,domain in zip(reg['queries'],result['root_domains']):
            seen=set()
            for root in domain:
                signature=validate_root(root,query,words);assert signature not in seen and all(len(u)<=maximum for u in root['units']);seen.add(signature);roots+=1
        before=readgz(R/(rid+'_roots_before_join.jsonl.gz'))[0];assert before['root_domains']==result['root_domains'] and before['complete'] and before['run_id']==rid
        keys=set();ranked=[]
        for i,solution in enumerate(result['solutions']):
            reading=validate_solution(solution,reg['queries'],words);assert all(len(u)<=maximum for u,c in solution['key']);key=tuple(tuple(z) for z in solution['key']);assert key not in keys;keys.add(key);ranked.append((reading,i));answers+=1
        groups=[]
        for reading,members in itertools.groupby(sorted(ranked),key=lambda z:z[0]):
            ids=[i for w,i in members];groups.append(dict(plaintext_words=list(reading),solution_indices=ids,key_count=len(ids)))
        grouping=readgz(R/(rid+'_reading_groups.jsonl.gz'))[0];assert grouping['groups']==groups and grouping['keys_found']==len(keys) and grouping['reading_groups_found']==len(groups) and grouping['historical_truth']=='UNKNOWN' and not grouping['historical_reading_certified']
        expected='CENSORED' if result['status']=='CENSORED' else 'NO_FIT' if not groups else 'MODEL_UNIQUE_READING' if len(groups)==1 else 'MODEL_AMBIGUOUS_READINGS';assert grouping['classification']==expected and grouping['model_unique_key']==(result['status']=='COMPLETE' and len(keys)==1) and grouping['model_unique_reading']==(result['status']=='COMPLETE' and len(groups)==1)
        if result['status']=='CENSORED':assert not result['unique_only_if_complete'] and not result['no_match_only_if_complete'] and grouping['counts_lower_bounds_if_censored'] and account['censor_reason'] is not None
        else:assert result['status']=='COMPLETE' and account['censor_reason'] is None and not grouping['counts_lower_bounds_if_censored']
        if maximum==1:
            baseline=load('results/E378/v1/'+view+'_prefix_6.json')['result'];assert result['status']==baseline['status']=='COMPLETE' and keys=={tuple(tuple(z) for z in k) for k in baseline['partial_keys']} and result['root_candidate_counts']==baseline['root_candidate_counts']
        if previous is not None:
            status='UNKNOWN_CENSORED'
            if previous['status']==result['status']=='COMPLETE':assert previous['keys']<=keys;status='PASS'
            nesting.append(dict(view=view,from_maximum=maximum-1,to_maximum=maximum,status=status))
        previous=dict(status=result['status'],keys=keys);summary=records[count];assert summary['run_id']==rid and summary['keys_found']==len(keys) and summary['reading_groups_found']==len(groups) and summary['root_counts']==[len(d) for d in result['root_domains']] and summary['model_classification']==expected and summary['historical_truth']=='UNKNOWN';count+=1;table.append(dict(view=view,maximum=maximum,status=result['status'],keys_found=len(keys),reading_groups_found=len(groups)))
        dump(R/'auditor_checkpoint.json',dict(completed=count,answers_forward_verified=answers,roots_forward_verified=roots,seconds=time.perf_counter()-start));assert time.perf_counter()-start<600
assert nesting==load(R/'nested_key_comparisons.json');producer=load(R/'producer_summary.json');pred=dict(N1='PASS',N2='UNKNOWN_CENSORED' if any(z['status']=='UNKNOWN_CENSORED' for z in nesting) else 'PASS',N3='PASS',N4='PASS',N5='PASS');assert all(pred[k]==producer['predictions'][k] for k in ['N1','N2','N4']);assert producer['complete_scopes']==sum(z['status']=='COMPLETE' for z in table) and producer['censored_scopes']==sum(z['status']=='CENSORED' for z in table)
dump(R/'independent_validation.json',dict(status='pass',all12_fullsix_scopes_verified=True,answers_forward_verified=answers,root_candidates_forward_verified=roots,all_reading_group_members_independently_sorted=True,all4_maximum1_baselines_unchanged=True,complete_nested_sets_checked=True,censored_nesting_unknown_preserved=True,predictions=pred,table=table,no_native_key_units_language_or_meaning_adopted=True,no_new_image_or_protected_research_values=True,complete_exhaustiveness_conditional_on_finite_qualified_solver=True,seconds=time.perf_counter()-start));print(load(R/'independent_validation.json'))
