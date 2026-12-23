from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
reg=load('data/metadata/E735_preregistration.json');verify_bindings(reg['bindings']);verify_bindings(load('data/metadata/E735_selection_code_freeze.json')['bindings'])
out=Path('results/E735/v1');inputs=Path('data/processed/E735');assert not out.exists() and not inputs.exists();out.mkdir(parents=True);inputs.mkdir(parents=True)
old=readgz('results/E732/v1/block_consistency.jsonl.gz');inverse={(q['case'],q['block_ordinal']):q for q in readgz('results/E734/v1/inverse_queries.jsonl.gz') if q.get('scope')=='EXPOSED_TRAIN_TYPES_ORACLE' and q.get('target_kind')=='ACTUAL'}
selected=None
for r in sorted(old,key=lambda r:(r['case'],r['block_ordinal'])):
    if r['disposition']!='READY' or r['identity'] or int(r['actual']['count'])==0:continue
    q=inverse[r['case'],r['block_ordinal']];length=len(r['target']);distinct=len(set(r['target']))
    if q['status']=='EXACT' and 40<=length<=120 and 12<=distinct<=22:selected=r;reference=q;break
if selected is None:
    dump(out/'selection_receipt.json',dict(utc=datetime.now(timezone.utc).isoformat(),status='NOT_READY_NO_ELIGIBLE_CASE',fallback_used=False));print('NOT_READY_NO_ELIGIBLE_CASE');raise SystemExit(0)
r=selected;alphabet=load('results/E732/v1/compiled_inventory.json')['alphabet'];index={s:i for i,s in enumerate(alphabet)}
rename={};cipher=[];key=[]
for unit in r['target']:
    if unit not in rename:rename[unit]=len(rename);key.append(index[unit])
    cipher.append(rename[unit])
vocab=readgz('results/E734/v1/vocabulary_oracles.jsonl.gz')[0];assert vocab['scope']=='EXPOSED_TRAIN_TYPES_ORACLE'
search_input=dict(ciphertext=cipher,visible_symbols=len(rename),plaintext_alphabet=alphabet,words=vocab['words'],rules=load('results/E732/v1/compiled_inventory.json')['rules'],max_states=10000,max_edges=100000,seconds_cap=600,max_compiler_records=1000000,max_trie_nodes=1000000)
dump(inputs/'search_input.json',search_input)
truth=dict(case=r['case'],block_ordinal=r['block_ordinal'],group_id=r['group_id'],quality_stratum=r['quality_stratum'],source_layer_stratum=r['source_layer_stratum'],source_role='PRIOR_TRAIN_ARTIFICIAL_CIPHER_CONTROL',plaintext_unit_stream=r['target'],provider_unit_words=r['words'],reference_visible_key=key,reference_units_by_cipher_label=[alphabet[i] for i in key],E732_provider_analysis_count=r['actual']['count'],E734_expected_known_map_analysis_count=reference['result']['count'],reference_excluded_from_search_input=True,no_native_key=True)
dump(out/'reference_truth.json',truth)
receipt=dict(utc=datetime.now(timezone.utc).isoformat(),status='SELECTED_FIRST_FIXED_CRITERIA',case=r['case'],block_ordinal=r['block_ordinal'],unit_length=len(cipher),visible_symbols=len(key),known_map_expected_count=reference['result']['count'],renaming='FIRST_OCCURRENCE_CANONICAL_LABELS',fallback_used=False,before_solver_implementation_and_search=True)
dump(out/'selection_receipt.json',receipt)
paths=[(inputs/'search_input.json').as_posix(),(out/'reference_truth.json').as_posix(),(out/'selection_receipt.json').as_posix()]
dump(Path('data/metadata/E735_case_selection_freeze.json'),dict(utc=datetime.now(timezone.utc).isoformat(),before_any_key_search=True,bindings={p:sha(p) for p in paths}))
print(receipt)
