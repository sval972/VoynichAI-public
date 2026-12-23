from pathlib import Path
from collections import Counter
import sys,gzip,json
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['input_freeze','prediction_freeze','evaluation_output_freeze']:verify_bindings(load('data/metadata/E702_'+n+'.json')['bindings'])
queries=read('results/E702/v1/INPUT/requests.jsonl.gz');truth={t['window_id']:t for t in read('results/E702/v1/INPUT/truth_only.jsonl.gz')};rows=[]
for q in queries:
    with gzip.open('results/E702/v1/PREDICTIONS/'+q['query_id']+'.json.gz','rt',encoding='utf8') as f:r=json.load(f)['result']
    candidates=r['retained_candidates'];indices=r['best_retained_candidate_indices'] if q['model_name']=='BASE_CONTINUOUS_M2' else [i for p in r['possible_best_retained'] for i in p['candidate_indices']];seen=set();t=truth[q['window_id']];alphabet=q['search_request']['alphabet'];columns=r['observed_columns'];occ=Counter(q['search_request']['units'])
    for i in indices:
        c=candidates[i];key=tuple(c['key_indices'])
        if key in seen:continue
        seen.add(key);differences=[]
        for j,u in enumerate(columns):
            true=t['teacher_observed_key'][u]['text'];predicted=alphabet[key[j]]
            if true!=predicted:differences.append(dict(observed_unit=u,true_character=true,true_Unicode=f'U+{ord(true):04X}',predicted_character=predicted,predicted_Unicode=f'U+{ord(predicted):04X}',occurrences=occ[u],cipher_positions=[k for k,v in enumerate(q['search_request']['units']) if v==u]))
        wrong=sum(d['occurrences'] for d in differences);assert wrong==sum(a!=b for a,b in zip(c['projected_text'],t['projected_stream'],strict=True));rows.append(dict(query_id=q['query_id'],window_id=q['window_id'],model=q['model_name'],best_key_indices=list(key),mapping_differences=differences,wrong_observed_mappings=len(differences),wrong_character_positions=wrong,descriptive_only_no_repair=True))
out=Path('results/E702/v1/DIAGNOSTIC');out.mkdir(parents=True,exist_ok=False);dump(out/'best_mapping_differences.json',rows);print([dict(query=r['query_id'],wrong_mappings=r['wrong_observed_mappings'],wrong_positions=r['wrong_character_positions'],differences=r['mapping_differences'] if r['wrong_observed_mappings']<=1 else 'SEE_SAVED_LEDGER') for r in rows])
