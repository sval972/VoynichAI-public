from pathlib import Path
import sys,gzip,json
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','qualification_code_freeze','qualification_output_freeze','transfer_code_freeze']:verify_bindings(load('data/metadata/E705_'+n+'.json')['bindings'])
rows=[]
for q in read('results/E702/v1/INPUT/requests.jsonl.gz'):
    path='results/E702/v1/PREDICTIONS/'+q['query_id']+'.json.gz'
    with gzip.open(path,'rt',encoding='utf8') as f:r=json.load(f)['result']
    rawkeys=r['best_retained_distinct_key_indices'] if q['model_name']=='BASE_CONTINUOUS_M2' else [c['key_indices'] for c in r['possible_best_retained']];columns=r['observed_columns'];alphabet=r['candidate_alphabet'];keys=[{u:alphabet[k[i]] for i,u in enumerate(columns)} for k in rawkeys];assert keys and all(len(k)==len(columns) and len(set(k.values()))==len(columns) for k in keys);rows.append(dict(keyset_id=q['query_id'],discovery_window_id=q['window_id'],discovery_start=q['window_start'],model_name=q['model_name'],alphabet=alphabet,observed_columns=columns,keys=keys,source_prediction_path=path,all_distinct_best_or_possible_best_keys_included=True,no_E702_truth_labels_used_for_selection=True,global_key_uniqueness_not_proven=True))
assert len(rows)==4;out=Path('results/E705/v1/KEYSETS');out.mkdir(parents=True,exist_ok=False);dump(out/'frozen_learned_keysets.json',rows);print([dict(keyset=r['keyset_id'],keys=len(r['keys']),observed_units=len(r['observed_columns'])) for r in rows])
