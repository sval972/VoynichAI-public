from pathlib import Path
from collections import Counter
import json,sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E707_full_key_oracle import evaluate,normalize,frontier_completions
for stage in ['preregistration','code_freeze','output_freeze','audit_code_freeze']:verify_bindings(load('data/metadata/E707_'+stage+'.json')['bindings'])
check_guard('E707_UNKNOWN_ASSOCIATION_FINITE_CONTROLS');out=Path('results/E707/v1');receipt=load(out/'run_receipt.json');assert receipt['fixtures']==16 and receipt['completed_pairs']==512 and receipt['unrun_pairs']==0 and receipt['generated_output_bytes']<=134217728
requests=load(out/'all_base_requests.json');counts=Counter();fullkeys=0;assignments=0
rows=[json.loads(line) for line in (out/'all_case_results.jsonl').read_text(encoding='utf8').splitlines()];assert len(rows)==len(requests)==512
for i,r in enumerate(rows):
    assert r['case']==i and r['base_request']==requests[i]['request']
    for kind in ['base','relaxed']:
        q=r[kind+'_request'];a=r[kind+'_result'];expected,keys,witnesses=evaluate(q);assert a['status']=='COMPLETE' and a['frontier']==[]
        assert normalize(a)==expected and a['found_partial_maps']==len(expected) and a['found_assignment_count']==sum(len(v) for v in expected.values())
        assert a['key_statement']==('COMPATIBLE_PARTIAL_MAPS_NOT_DISTINCT_COMPLETION_COUNT' if expected else 'NO_COMPATIBLE_COMPLETION')
        assert a['uncovered_units_not_filled'] and a['word_boundaries_not_asserted'] and a['semantic_truth_not_asserted']
        counts[kind+'_empty' if not expected else kind+'_compatible']+=1;counts[kind+'_partial_maps']+=len(expected);fullkeys+=len(keys);assignments+=len(witnesses)
        if kind=='base':base_keys=keys
        else:assert base_keys<=keys;counts['strict_full_key_gains']+=int(base_keys<keys)
    q=r['base_request'];relaxed=r['relaxed_request'];assert q['alphabet']==relaxed['alphabet'] and q['rows']==relaxed['rows'] and q['distinct_rows']==relaxed['distinct_rows']
    for a,b in zip(q['clues'],relaxed['clues'],strict=True):assert b==dict(a,allowed_placements=None)
examples=load(out/'fixed_examples.json');byname={x['name']:x for x in examples};assert len(examples)==9
for x in examples:
    q=x['request'];a=x['result'];expected,keys,witnesses=evaluate(q)
    if a['status']=='COMPLETE':assert normalize(a)==expected
    else:assert a['key_statement']=='UNRESOLVED';frontier_completions(q,a)
assert byname['WRONG_SAME_PATTERN']['result']['found_partial_maps']==2
assert byname['UNKNOWN_ROWS']['result']['found_partial_maps']==2 and byname['ONE_ROW_SUPPORTED']['result']['found_partial_maps']==1
assert byname['GLOBAL_CONFLICT']['result']['found_partial_maps']==0
assert (byname['DUPLICATE_SPELLING']['result']['found_partial_maps'],byname['DUPLICATE_SPELLING']['result']['found_assignment_count'])==(1,2)
e,k,w=evaluate(byname['ONE_PARTIAL_TWO_FULL']['request']);assert len(e)==1 and len(k)==2
assert all(byname['CENSOR_'+str(i)]['result']['status']=='CENSORED_NODE_LIMIT' for i in [0,1,2])
summary=dict(all_complete=True,fixtures=16,base_cases=512,relaxed_cases=512,independent_full_key_questions=1024,paired_monotonicity_checks=512,full_key_completion_instances=fullkeys,placement_assignment_instances=assignments,counts=dict(counts),fixed_examples=9,intentional_censors=3,all_frontier_coverage_checked=True,no_historical_or_native_input=True,no_semantic_or_translation_claim=True)
dump(out/'independent_audit_summary.json',summary);print(summary)
