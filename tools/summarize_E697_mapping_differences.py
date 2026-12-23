"""Descriptive report ledger only; no search/model/selection change."""
from pathlib import Path
from collections import Counter
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['input_freeze','prediction_freeze','evaluation_output_freeze']:verify_bindings(load('data/metadata/E697_'+n+'.json')['bindings'])
requests={r['query_id']:r for r in read('results/E697/v1/INPUT/requests.jsonl.gz')};truth={r['query_id']:r for r in read('results/E697/v1/INPUT/truth_only.jsonl.gz')};best=load('results/E697/v1/EVALUATION/all_best_retained_keys_and_texts.json');seen=set();rows=[]
for b in best:
    qid=b['query_id'];key=tuple(b['key_indices'])
    if (qid,key) in seen:continue
    seen.add((qid,key));q=requests[qid];t=truth[qid];columns=sorted(set(q['search_request']['units']));alphabet=q['search_request']['alphabet'];counts=Counter(q['search_request']['units']);diff=[]
    for i,u in enumerate(columns):
        teacher=t['teacher_observed_key'][u]['text'];predicted=alphabet[key[i]]
        if teacher!=predicted:diff.append(dict(observed_unit=u,true_character=teacher,true_Unicode=f'U+{ord(teacher):04X}',predicted_character=predicted,predicted_Unicode=f'U+{ord(predicted):04X}',occurrences=counts[u],cipher_positions=[j for j,v in enumerate(q['search_request']['units']) if v==u]))
    assert sum(d['occurrences'] for d in diff)==len(t['projected_stream'])-b['correct_character_positions'];rows.append(dict(query_id=qid,best_key_indices=list(key),mapping_differences=diff,wrong_observed_mappings=len(diff),wrong_character_positions=sum(d['occurrences'] for d in diff),descriptive_only_no_repair=True))
out=Path('results/E697/v1/DIAGNOSTIC');out.mkdir(parents=True,exist_ok=False);dump(out/'best_mapping_differences.json',rows);print([dict(query=r['query_id'],wrong_mappings=r['wrong_observed_mappings'],wrong_positions=r['wrong_character_positions'],differences=r['mapping_differences'] if r['wrong_observed_mappings']<=1 else 'SEE_SAVED_LEDGER') for r in rows])
