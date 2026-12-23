from pathlib import Path
import sys,gzip,json,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E409_bounded_bitset_blocks import solve
from tools.E406_forward_oracle import keys,forward,canonical
verify_bindings(load('data/metadata/E409_audit_freeze_v1.json')['bindings']);reg=load('data/metadata/E409_preregistration.json');verify_bindings(reg['bindings']);R=Path('results/E409/v1');start=time.perf_counter();catalog={m:keys(m) for m in [1,2,3]};source=readgz('results/E406/v1/all_cases.jsonl.gz');resources=readgz(R/'complete_case_resource_records.jsonl.gz');assert len(source)==len(resources)==17199;cache={}
for case,record in zip(source,resources):
    result=solve(case['queries'],case['words'],case['maximum']);assert result['result']==case['result'];assert record['case']==case['case']
    for k in ['root_visits','compatibility_intersections','phase_at_end','censor_reason','root_domains_complete','index_lookup_cost_not_in_intersection_counter']:assert result['resource_accounting'][k]==record['resource_accounting'][k]
    pair=tuple(case['queries']);m=case['maximum']
    if (pair,m) not in cache:cache[pair,m]=[s for key in catalog[m] if (s:=forward(pair,key)) is not None]
    expected=[s for s in cache[pair,m] if all(w in case['words'] for w in s['plaintext_words'])];assert canonical(result['result']['solutions'])==canonical(expected);assert time.perf_counter()-start<180
caps=readgz(R/'all_cap_controls.jsonl.gz');assert len(caps)==160;censored=collections.Counter()
for control in caps:
    case=source[control['case']];saved=control['output'];actual=solve(case['queries'],case['words'],case['maximum'],**control['kwargs']);assert actual['result']==saved['result']
    for k in ['root_visits','compatibility_intersections','phase_at_end','censor_reason','root_domains_complete','index_lookup_cost_not_in_intersection_counter']:assert actual['resource_accounting'][k]==saved['resource_accounting'][k]
    oracle=[s for s in cache[tuple(case['queries']),case['maximum']] if all(w in case['words'] for w in s['plaintext_words'])];assert set(canonical(saved['result']['solutions']))<=set(canonical(oracle))
    if saved['result']['status']=='CENSORED':
        censored[control['budget']]+=1;assert not saved['result']['unique_only_if_complete'] and not saved['result']['no_match_only_if_complete']
    if control['budget']=='root':assert saved['resource_accounting']['root_visits']<=1
    if control['budget']=='work':assert saved['resource_accounting']['compatibility_intersections']<=1
summary=load(R/'producer_summary.json');assert dict(censored)==summary['censored_by_budget'] and all(censored[z]>0 for z in ['root','work','node','solution','time'])
dump(R/'independent_validation.json',dict(status='pass',all17199_complete_result_dictionaries_exact_and_forward_oracle_equal=True,all160_cap_outputs_replayed_and_oracle_subsets=True,censored_by_budget=dict(censored),resource_counters_replayed_not_seconds=True,complete_answers_bound_to_unchanged_E406_full_ledger_no_duplicate_needed=True,full_state_node_traces_not_independently_replayed=True,predictions={k:'PASS' for k in ['B1','B2','B3','B4','B5']},no_native_or_comparative_values=True,seconds=time.perf_counter()-start));print(load(R/'independent_validation.json'))
