from pathlib import Path
from itertools import product
from collections import Counter
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.E692_exhaustive_stream_oracle import check_result,decoded
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for p in Path('data/metadata').glob('E692*.json'):
    d=load(p)
    if 'bindings' in d:verify_bindings(d['bindings'])
check_guard('E692_EXACT_JOINT_KEY_SEGMENTATION_QUALIFICATION');check_guard('E692_MATERIALIZED_FIXED_FIXTURE_EXAMPLES');rows=read('results/E692/v1/QUALIFICATION/all_questions.jsonl.gz');assert len(rows)==1024;counts=Counter();readings=Counter();full=decodecounts=maps=aligned=0;multi_key_single_text=0
for i,row in enumerate(rows):
    q=row['question'];assert q['case']==i and 1<=len(set(q['units']))<=3 and 1<=len(q['units'])<=10 and set(q['domains'])==set(q['units']);r=row['result'];assert r['status']=='COMPLETE';oracle=check_result(q,r);full+=oracle['full_assignments'];decodecounts+=oracle['distinct_decoded_strings_evaluated'];assert row['full_assignments']==oracle['full_assignments'] and row['distinct_decoded_strings_evaluated']==oracle['distinct_decoded_strings_evaluated'];counts[r['key_status']]+=1;readings[r['reading_status']]+=1;maps+=r['compatible_observed_maps'];aligned+=r['aligned_compatible_maps'];multi_key_single_text+=r['compatible_observed_maps']>1 and r['distinct_projected_strings']==1
    alternate=row['alternate_gap_positions'];assert alternate==list(range(1,len(q['units'])));other=row['alternate_result'];assert other['status']=='COMPLETE';check_result(dict(q,gap_positions=alternate),other)
    def continuous(result):return [{k:v for k,v in item.items() if k not in ['aligned_gap_comparator','aligned_group_words']} for item in result['compatible_keys']]
    assert continuous(r)==continuous(other)
    for key in ['nodes_visited','prefix_prunes','undefined_copy_prunes','literal_collision_prunes','compatible_observed_maps','distinct_projected_strings','key_status','reading_status']:assert r[key]==other[key]
    # Independently enumerate the aligned comparator even before W+ filtering.
    alphabet=sorted(q['domains']);aligned_full=[]
    for assignment in product(*(range(len(q['domains'][u])) for u in alphabet)):
        vals=[q['domains'][u][assignment[j]]['text'] for j,u in enumerate(alphabet) if q['domains'][u][assignment[j]]['kind']=='LITERAL']
        if q['literal_values_distinct'] and len(vals)!=len(set(vals)):continue
        d=decoded(q['units'],q['domains'],assignment,set(q['eligible']),q['gap_positions'])
        if d is not None and all(w in q['words'] for w in d['groups']):aligned_full.append(tuple(assignment))
    acceptedkeys={tuple(x['assignment_indices']) for x in r['compatible_keys']};assert set(aligned_full)<=acceptedkeys and set(aligned_full)=={tuple(x['assignment_indices']) for x in r['compatible_keys'] if x['aligned_gap_comparator']}
summary=load('results/E692/v1/QUALIFICATION/summary.json');assert summary['key_status_counts']==dict(counts) and summary['full_assignments']==full==19582 and summary['distinct_decoded_strings_evaluated']==decodecounts==9753
examples=load('results/E692/v1/EXAMPLES/all_fixed_examples.json');assert len(examples)==11;byname={x['name']:x for x in examples}
for x in examples:
    oracle=check_result(x['question'],x['result']);assert x['exhaustive_compatible_maps']==len(oracle['results'])
true=byname['SHIFTED_CIPHER_GAP']['result'];wrong=byname['WRONG_DICTIONARY_FALSE_UNIQUE']['result'];assert true['compatible_observed_maps']==wrong['compatible_observed_maps']==1 and true['compatible_keys'][0]['observed_key']!=wrong['compatible_keys'][0]['observed_key'];assert true['aligned_compatible_maps']==0 and byname['TRUE_GAP_COMPARATOR']['result']['aligned_compatible_maps']==1;assert byname['OMITTED_WORD']['result']['compatible_observed_maps']==0
for name in ['CENSOR_BEFORE_KEY','CENSOR_AFTER_ONE_FOUND_KEY']:
    r=byname[name]['result'];assert r['status']=='CENSORED_NODE_LIMIT' and r['key_status']==r['reading_status']=='UNRESOLVED_CENSORED' and r['unexplored_frontier_count']>0
tree=ast.parse(Path('src/statistics/joint_stream_key.py').read_text(encoding='utf8'));imports=[n.module for n in ast.walk(tree) if isinstance(n,ast.ImportFrom)];assert imports==['collections'] and not any(isinstance(n,ast.Import) for n in ast.walk(tree));fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='infer_stream_keys');assert [a.arg for a in fn.args.args]==['units','domains','words','eligible','literal_values_distinct','max_nodes','gap_positions'];assert not any(isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id in ['open','eval','exec','compile'] for n in ast.walk(tree))
audit=dict(all_complete=True,base_questions=1024,alternate_gap_questions=1024,full_assignment_checks_base=full,distinct_decoded_strings_base=decodecounts,key_status_counts=dict(counts),reading_status_counts=dict(readings),total_compatible_maps=maps,total_aligned_compatible_maps=aligned,multi_key_unique_text_cases=multi_key_single_text,fixed_examples=11,intended_node_censor_examples=2,all_keys_strings_segmentation_counts_and_certificates_verified=True,aligned_full_key_sets_independently_enumerated=True,continuous_inference_gap_invariant=True,producer_search_receives_no_teacher_key_target_or_seed=True,no_producer_trie_search_segmentation_import=True,no_native_or_historical_source_use=True);dump(Path('results/E692/v1/independent_audit.json'),audit);print(audit)
