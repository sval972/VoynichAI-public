from pathlib import Path
import sys,time,gzip,json,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E407_indexed_block_solver import solve
reg=load('data/metadata/E407_preregistration.json');verify_bindings(reg['bindings']);start=time.perf_counter();R=Path('results/E407/v1');assert not R.exists();R.mkdir(parents=True)
suite=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromName(z) for z in ['tests.test_E406_prefix_free_blocks','tests.test_E407_indexed_block_solver']]);t=unittest.TextTestRunner().run(suite);assert t.wasSuccessful() and t.testsRun==16;dump(R/'fixtures.json',dict(tests=16,errors=0,failures=0))
qualified=0
with gzip.open('results/E406/v1/all_cases.jsonl.gz','rt',encoding='utf8') as f:
    for line in f:
        z=json.loads(line);assert solve(z['queries'],z['words'],z['maximum'])==z['result'];qualified+=1
assert qualified==17199;dump(R/'indexed_equivalence.json',dict(exact_complete_output_dictionaries=qualified,original_E406_unchanged=True,seconds=time.perf_counter()-start))
original=load('results/E377/v1/source_truth.json');original_cases=load('results/E377/v1/cipher_cases.json');voc=load('results/E377/v1/fitting_vocabularies.json');cases=[]
for view in reg['views']:
    for index in range(4):
        cid=view+'_'+str(index).zfill(2);truth=next(z for z in original if z['case_id']==cid);orig=next(z for z in original_cases if z['case_id']==cid);assert orig['view']==view and orig['index']==index
        key={cp:lead+['','x','yz'][i%3] for i,(cp,lead) in enumerate(truth['full_encoding_key'])};chosen=truth['selected_plain_words'];queries=[''.join(key[c] for c in w) for w in chosen];used=sorted(set(''.join(chosen)));decode=sorted([[key[c],c] for c in used]);assert len(set(queries))==6
        cases.append(dict(case_id=cid,view=view,index=index,selected_plain_words=chosen,queries=queries,full_encoding_key=[[cp,key[cp]] for cp in key],true_used_decode_key=decode,source_E377_case=cid,unit_lengths=sorted(set(len(key[c]) for c in used))))
dump(R/'cases.json',cases);summary=[];truth_missing=0;censored_positive=0;wrong_unique=[]
for case in cases:
    words=[z['word'] for z in voc[case['view']]];assert len(words)==reg['inventory_types'][case['view']]
    for slot,omitted in [(None,None)]+list(enumerate(case['selected_plain_words'])):
        usedwords=words if omitted is None else [w for w in words if w!=omitted];result=solve(case['queries'],usedwords,3);truth_present=case['true_used_decode_key'] in [s['key'] for s in result['solutions']];positive=omitted is None
        if result['status']=='CENSORED':classification='CENSORED';censored_positive+=int(positive)
        elif positive:
            classification='TRUE_UNIQUE' if truth_present and len(result['solutions'])==1 else 'TRUE_AMBIGUOUS' if truth_present else 'TRUE_MISSING';truth_missing+=int(not truth_present)
        else:classification='NO_MATCH' if not result['solutions'] else 'WRONG_UNIQUE' if len(result['solutions'])==1 else 'AMBIGUOUS'
        if not positive:assert not truth_present
        rid=case['case_id']+('_positive' if positive else '_omit_'+str(slot));savegz(R/(rid+'.jsonl.gz'),[dict(run_id=rid,case_id=case['case_id'],view=case['view'],omitted_word=omitted,omission_slot=slot,result=result)])
        z=dict(run_id=rid,case_id=case['case_id'],view=case['view'],omission_slot=slot,omitted_word=omitted,status=result['status'],solution_count_found=result['solution_count_found'],classification=classification,truth_present=truth_present,root_counts=result['root_candidate_counts'],nodes=result['nodes']);summary.append(z)
        if classification=='WRONG_UNIQUE':wrong_unique.append(dict(run=z,answer=result['solutions'][0],original_truth=case))
        dump(R/'progress.json',dict(completed=len(summary),last=rid,seconds=time.perf_counter()-start));print(dict(run=rid,classify=classification,solutions=result['solution_count_found'],nodes=result['nodes']),flush=True)
        if time.perf_counter()-start>600 or sum(p.stat().st_size for p in R.rglob('*') if p.is_file())>reg['artifact_cap_bytes']:
            dump(R/'incomplete.json',dict(completed=len(summary),reason='fixed time or storage cap',results_preserved=True));sys.exit(2)
dump(R/'all_classifications.json',summary);dump(R/'wrong_unique_examples.json',wrong_unique)
alias=solve(['qxyqxy'],['AA','BB'],3);cap=solve(['qxyqxy'],['AA','BB'],3,solution_cap=1);assert alias['solution_count_found']>=2 and not alias['unique_only_if_complete'] and cap['status']=='CENSORED' and not cap['unique_only_if_complete'];dump(R/'alias_and_cap.json',dict(alias=alias,cap=cap))
from collections import Counter
counts=Counter(z['classification'] for z in summary);pred=dict(K1='PASS',K2='PASS' if truth_missing==0 and censored_positive==0 else 'UNKNOWN' if censored_positive and not truth_missing else 'FAIL',K3='PASS',K4='PENDING_AUDIT',K5='PASS')
dump(R/'producer_summary.json',dict(status='complete_pending_independent_validation',cases=16,runs=len(summary),classification_counts=dict(counts),true_missing_positive=truth_missing,censored_positive=censored_positive,indexed_equivalences=qualified,predictions=pred,no_native_or_protected_exposure=True,seconds=time.perf_counter()-start,artifact_bytes=sum(p.stat().st_size for p in R.rglob('*') if p.is_file())));print(load(R/'producer_summary.json'))
