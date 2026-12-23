from pathlib import Path
import sys,gzip,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E407_indexed_block_solver import solve
verify_bindings(load('data/metadata/E407_negative_audit_freeze_v1.json')['bindings']);reg=load('data/metadata/E407_preregistration.json');verify_bindings(reg['bindings']);R=Path('results/E407/v1');guard=load('logs/storage_resume_2026_10_03/E407_known_block_producer_v1_guard.json');stop=load(R/'external_cap_stop_v2.json');assert guard['worker_pid']==stop['worker_pid']==10600 and guard['storage_events']==[] and guard['stop_reason'] is None and guard['worker_returncode']!=0 and stop['actual_elapsed_since_guard_start']>=600 and stop['identity_checked_before_stop']
assert not list(R.glob('*_positive.jsonl.gz')) and not list(R.glob('*_omit_*.jsonl.gz')) and not (R/'producer_summary.json').exists();assert load(R/'fixtures.json')['tests']==16
count=0
with gzip.open('results/E406/v1/all_cases.jsonl.gz','rt',encoding='utf8') as f:
    for line in f:
        row=json.loads(line);assert solve(row['queries'],row['words'],row['maximum'])==row['result'];count+=1
assert count==17199==load(R/'indexed_equivalence.json')['exact_complete_output_dictionaries'];cases=load(R/'cases.json');truth={z['case_id']:z for z in load('results/E377/v1/source_truth.json')};voc=load('results/E377/v1/fitting_vocabularies.json');expectedids=[v+'_'+str(i).zfill(2) for v in reg['views'] for i in range(4)];assert [z['case_id'] for z in cases]==expectedids
for case in cases:
    original=truth[case['case_id']];mapping={cp:lead+('' if i%3==0 else 'x' if i%3==1 else 'yz') for i,(cp,lead) in enumerate(original['full_encoding_key'])};assert case['full_encoding_key']==[[cp,u] for cp,u in mapping.items()] and case['selected_plain_words']==original['selected_plain_words'];queries=[''.join(mapping[c] for c in w) for w in original['selected_plain_words']];assert case['queries']==queries
    key={mapping[c]:c for c in set(''.join(original['selected_plain_words']))};assert len(key)==len(set(key.values())) and not any(u!=v and v.startswith(u) for u in key for v in key);assert case['true_used_decode_key']==[list(z) for z in sorted(key.items())]
    for q,w in zip(queries,original['selected_plain_words']):
        cursor=0;chars=[]
        while cursor<len(q):
            match=[(u,c) for u,c in key.items() if q[cursor:cursor+len(u)]==u];assert len(match)==1;u,c=match[0];cursor+=len(u);chars.append(c)
        assert ''.join(chars)==w and w in {r['word'] for r in voc[case['view']]}
dump(R/'negative_independent_validation.json',dict(status='pass',known_cipher_experiment_status='INCOMPLETE',indexed_equivalence_cases=17199,constructed_source_truth_cases_verified=16,complete_long_case_results=0,omission_results=0,predictions=dict(K1='PASS',K2='NOT_EVALUATED',K3='NOT_EVALUATED',K4='NOT_EVALUATED',K5='NOT_RUN'),registered_seconds=600,actual_stop_elapsed_seconds=stop['actual_elapsed_since_guard_start'],cap_overrun_seconds=stop['actual_elapsed_since_guard_start']-600,unfinished_in_memory_search_not_retained=True,no_negative_or_positive_native_inference=True,physical_storage_guard_clean=True));print(load(R/'negative_independent_validation.json'))
