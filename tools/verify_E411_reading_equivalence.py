from pathlib import Path
import sys,time,itertools,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E411_audit_freeze_v1.json')['bindings']);reg=load('data/metadata/E411_preregistration.json');verify_bindings(reg['bindings']);start=time.perf_counter();R=Path('results/E411/v1');cases={z['case_id']:z for z in load('results/E407/v1/cases.json')};scopes=load('results/E410/v1/all_classifications.json');summaries=load(R/'all_run_summaries.json');assert len(scopes)==len(summaries)==112;total=0;classes=collections.Counter();multiple=0
def independent(solutions,status,truth):
    ranked=sorted((tuple(s['plaintext_words']),i) for i,s in enumerate(solutions));groups=[];true=tuple(truth)
    for words,items in itertools.groupby(ranked,key=lambda z:z[0]):
        indices=[i for w,i in items];groups.append(dict(plaintext_words=list(words),solution_indices=indices,key_count=len(indices),matches_known_truth=words==true))
    found=any(g['matches_known_truth'] for g in groups)
    if status=='CENSORED':cl='CENSORED'
    elif not groups:cl='NO_MATCH'
    elif len(groups)==1:cl='TRUE_UNIQUE_READING' if found else 'FALSE_UNIQUE_READING'
    else:cl='AMBIGUOUS_INCLUDING_TRUE' if found else 'AMBIGUOUS_EXCLUDING_TRUE'
    return dict(status=status,classification=cl,keys_found=len(solutions),reading_groups_found=len(groups),true_reading_found=found,unique_reading_certified=status=='COMPLETE' and len(groups)==1,unique_key_certified=status=='COMPLETE' and len(solutions)==1,multiple_keys_same_reading_groups=sum(g['key_count']>1 for g in groups),counts_are_lower_bounds_if_censored=status=='CENSORED',groups=groups)
for scope,short in zip(scopes,summaries):
    rid=scope['run_id'];source=readgz('results/E410/v1/'+rid+'.jsonl.gz')[0];saved=readgz(R/(rid+'_groups.jsonl.gz'))[0];truth=cases[scope['case_id']]['selected_plain_words'];expected=independent(source['result']['solutions'],source['result']['status'],truth);assert saved['run_id']==rid and saved['true_plaintext_words']==truth and saved['source_answer_sha256']==sha(saved['source_answer_path']) and saved['grouping']==expected
    ordinals=sorted(i for g in expected['groups'] for i in g['solution_indices']);assert ordinals==list(range(len(source['result']['solutions'])));assert all(short[k]==v for k,v in expected.items() if k!='groups');assert short['omission_slot']==scope['omission_slot'] and short['view']==scope['view'] and short['omitted_word']==scope['omitted_word'];total+=len(ordinals);classes[expected['classification']]+=1;multiple+=int(expected['multiple_keys_same_reading_groups']>0)
    if expected['unique_key_certified']:assert expected['unique_reading_certified']
    if expected['status']=='CENSORED':assert not expected['unique_key_certified'] and not expected['unique_reading_certified']
    dump(R/'auditor_checkpoint.json',dict(completed_runs=sum(classes.values()),keys_checked=total,seconds=time.perf_counter()-start));assert time.perf_counter()-start<600
toy=readgz(R/'toy_controls.jsonl.gz');assert len(toy)==4
for z in toy:assert independent(z['result']['solutions'],z['result']['status'],z['truth'])==z['grouping']
assert [z['grouping']['keys_found'] for z in toy]==[3,3,6,1] and [z['grouping']['classification'] for z in toy]==['TRUE_UNIQUE_READING','FALSE_UNIQUE_READING','AMBIGUOUS_INCLUDING_TRUE','CENSORED'];assert not toy[-1]['grouping']['unique_reading_certified']
summary=load(R/'producer_summary.json');assert total==summary['retained_answer_keys']==2476269 and dict(classes)==summary['classification_counts'] and multiple==summary['runs_with_multiple_keys_same_literal_reading']==49 and classes['FALSE_UNIQUE_READING']==0
dump(R/'independent_validation.json',dict(status='pass',runs=112,answer_indices_partitioned_and_sorted_independently=total,every_group_member_reading_truth_flag_and_certification_exact=True,classification_counts=dict(classes),runs_with_multiple_keys_same_literal_reading=multiple,real_complete_false_unique_readings=0,toy_false_unique_reading_despite3_keys=True,censoring_unchanged_no_uniqueness_certified_from_partial_sets=True,predictions={k:'PASS' for k in ['T1','T2','T3','T4','T5']},no_native_or_semantic_language_claim=True,seconds=time.perf_counter()-start));print(load(R/'independent_validation.json'))
