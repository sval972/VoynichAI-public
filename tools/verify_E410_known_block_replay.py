from pathlib import Path
import sys,time,json,hashlib,unittest,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E410_forward_checks import validate_solution,validate_root
freeze=load('data/metadata/E410_audit_freeze_v1.json');verify_bindings(freeze['bindings']);reg=load('data/metadata/E410_preregistration.json');verify_bindings(reg['bindings']);start=time.perf_counter();R=Path('results/E410/v1');tests=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromName('tests.test_E410_forward_checks'));assert tests.wasSuccessful() and tests.testsRun==7
cases=load('results/E407/v1/cases.json');voc=load('results/E377/v1/fitting_vocabularies.json');summaries=load(R/'all_classifications.json');given=load(R/'producer_summary.json');assert len(cases)==16 and len(summaries)==112
count=0;answers=0;root_candidates=0;root_sets=0;root_refs=0;truth_missing=0;positive_censored=0;classification=collections.Counter();censor_reasons=collections.Counter();max_seconds=0.;max_roots=0;max_work=0;max_nodes=0;max_solutions=0
def domainsha(domains):return hashlib.sha256(json.dumps(domains,ensure_ascii=False,separators=(',',':')).encode('utf8')).hexdigest()
for case in cases:
    original_words={z['word'] for z in voc[case['view']]};positive_roots=None;root_sets_signatures=None;positive_path=None;positive_filehash=None
    for slot,omitted in [(None,None)]+list(enumerate(case['selected_plain_words'])):
        rid=case['case_id']+('_positive' if omitted is None else '_omit_'+str(slot));rows=readgz(R/(rid+'.jsonl.gz'));assert len(rows)==1;row=rows[0];result=row['result'];account=row['resource_accounting'];ref=row['root_reference'];assert row['run_id']==rid and row['case_id']==case['case_id'] and row['view']==case['view'] and row['omission_slot']==slot and row['omitted_word']==omitted;words=original_words if omitted is None else original_words-{omitted}
        if ref['kind']=='positive_full_roots_filter':
            assert positive_roots is not None and ref['path']==positive_path and ref['sha256']==positive_filehash and ref['excluded_plaintext_word']==omitted
            domains=[[c for c in d if c['plaintext']!=omitted] for d in positive_roots];root_refs+=1
        else:
            assert ref['kind']=='explicit' and sha(ref['path'])==ref['sha256'];rootrows=readgz(ref['path']);assert len(rootrows)==1 and rootrows[0]['run_id']==rid;domains=rootrows[0]['root_domains'];root_sets+=1
            for query,domain in zip(case['queries'],domains):
                signatures=set()
                for candidate in domain:
                    signature=validate_root(candidate,query,words);assert signature not in signatures;signatures.add(signature);root_candidates+=1
            if omitted is None and rootrows[0]['complete']:
                positive_roots=domains;positive_path=ref['path'];positive_filehash=ref['sha256'];root_sets_signatures=[{(tuple(c['units']),c['plaintext']) for c in d} for d in domains]
        assert domainsha(domains)==ref['canonical_root_domains_sha256'] and [len(d) for d in domains]==result['root_candidate_counts'];assert result['queries']==case['queries'] and result['dictionary_types']==len(words) and result['maximum_unit_length']==3
        assert account['root_visits']<=1000000 and account['compatibility_intersections']<=10000000 and result['nodes']<=500000 and result['solution_count_found']<=50000;max_seconds=max(max_seconds,account['seconds']);max_roots=max(max_roots,account['root_visits']);max_work=max(max_work,account['compatibility_intersections']);max_nodes=max(max_nodes,result['nodes']);max_solutions=max(max_solutions,result['solution_count_found'])
        if result['status']=='CENSORED':assert not result['no_match_only_if_complete'] and not result['unique_only_if_complete'] and account['censor_reason'] is not None;censor_reasons[account['censor_reason']]+=1
        else:assert result['status']=='COMPLETE' and account['censor_reason'] is None and result['no_match_only_if_complete']==(not result['solutions']) and result['unique_only_if_complete']==(len(result['solutions'])==1)
        seen=set();truepresent=False
        signatures=root_sets_signatures if positive_roots is not None else [{(tuple(c['units']),c['plaintext']) for c in d} for d in domains]
        for solution in result['solutions']:
            validate_solution(solution,case['queries'],words);key=tuple(tuple(z) for z in solution['key']);assert key not in seen;seen.add(key);truepresent|=solution['key']==case['true_used_decode_key']
            for i,(route,word) in enumerate(zip(solution['segmentations'],solution['plaintext_words'])):assert (tuple(route),word) in signatures[i]
            answers+=1
            if answers%5000==0:
                dump(R/'auditor_checkpoint.json',dict(completed_runs=count,checked_answers=answers,seconds=time.perf_counter()-start));assert time.perf_counter()-start<1200
        assert len(seen)==result['solution_count_found'];positive=slot is None
        if not positive:assert not truepresent
        if result['status']=='CENSORED':cl='CENSORED';positive_censored+=int(positive)
        elif positive:cl='TRUE_UNIQUE' if truepresent and len(seen)==1 else 'TRUE_AMBIGUOUS' if truepresent else 'TRUE_MISSING';truth_missing+=int(not truepresent)
        else:cl='NO_MATCH' if not seen else 'WRONG_UNIQUE' if len(seen)==1 else 'AMBIGUOUS'
        expected=summaries[count];assert expected['run_id']==rid and expected['classification']==cl and expected['status']==result['status'] and expected['solutions_found']==len(seen) and expected['truth_present']==truepresent and expected['root_counts']==result['root_candidate_counts'] and expected['nodes']==result['nodes'] and expected['resources']==account;classification[cl]+=1;count+=1
        dump(R/'auditor_checkpoint.json',dict(completed_runs=count,checked_answers=answers,checked_root_candidates=root_candidates,seconds=time.perf_counter()-start));print(dict(checked_run=rid,checked_answers=answers,seconds=time.perf_counter()-start),flush=True);assert time.perf_counter()-start<1200
assert count==112 and truth_missing==given['positive_true_missing']==0 and positive_censored==given['positive_censored']==9 and dict(classification)==given['classification_counts']
control=readgz(R/'alias_and_cap.jsonl.gz')[0];assert control['alias']['result']['status']=='COMPLETE' and not control['alias']['result']['unique_only_if_complete'] and len(control['alias']['result']['solutions'])>=2 and control['cap']['result']['status']=='CENSORED' and not control['cap']['result']['unique_only_if_complete']
for label in ['alias','cap']:
    for solution in control[label]['result']['solutions']:validate_solution(solution,['qxyqxy'],{'AA','BB'})
pred=dict(R1='UNKNOWN_CENSORED' if positive_censored else 'PASS',R2='PASS',R3='PASS',R4='PASS',R5='PASS');assert all(pred[k]==given['predictions'][k] for k in ['R1','R2','R4','R5'])
dump(R/'independent_validation.json',dict(status='pass',cases=16,runs=112,found_answers_forward_verified=answers,explicit_root_sets_checked=root_sets,root_candidates_forward_verified=root_candidates,filtered_root_references_checked=root_refs,classification_counts=dict(classification),censor_reasons=dict(censor_reasons),predictions=pred,all_positive_complete_readiness=False,positive_censored=9,complete_positive_true_missing=0,maximum_observed_search_seconds=max_seconds,time_cooperative_not_hard_deadline=True,maximum_resource_counters=dict(root_visits=max_roots,compatibility_intersections=max_work,nodes=max_nodes,solutions=max_solutions),complete_realistic_search_not_independently_exhaustive_beyond_finite_qualification=True,no_native_or_protected_values=True,seconds=time.perf_counter()-start));print(load(R/'independent_validation.json'))
