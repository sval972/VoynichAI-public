from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
import sys,unittest,io
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.fresh_known_key_control import select_fresh
from tests.test_fresh_known_key_control import TestFreshKnownKeyControl
verify_bindings(load('data/metadata/E745_preregistration.json')['bindings']);verify_bindings(load('data/metadata/E745_selection_code_freeze.json')['bindings'])
out=Path('results/E745/v1');data=Path('data/processed/E745');assert not out.exists() and not data.exists();out.mkdir(parents=True);data.mkdir(parents=True)
s=io.StringIO();t=unittest.TextTestRunner(stream=s,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(TestFreshKnownKeyControl));dump(out/'selection_tests.json',dict(all_complete=t.wasSuccessful(),tests=t.testsRun,output=s.getvalue()));assert t.wasSuccessful()
rows=readgz('results/E732/v1/block_consistency.jsonl.gz');inv={(q['case'],q['block_ordinal']):q for q in readgz('results/E734/v1/inverse_queries.jsonl.gz') if q.get('scope')=='EXPOSED_TRAIN_TYPES_ORACLE' and q.get('target_kind')=='ACTUAL'};r,q,excluded=select_fresh(rows,inv)
if r is None:dump(out/'selection_receipt.json',dict(status='NOT_READY_NO_ELIGIBLE_FRESH_CASE',fallback=False,excluded_groups=excluded));print('NOT_READY');raise SystemExit(0)
model=load('results/E743/v1/presentation_input.json');source=load('results/E732/v1/compiled_inventory.json');rules=[{k:rr[k] for k in ('id','u','v','w')} for rr in source['rules']];assert Counter(tuple(rr[k] for k in ('u','v','w')) for rr in rules)==Counter(map(tuple,model['triples'])) and source['alphabet']==model['alphabet']
alphabet=model['alphabet'];units=[];cipher=[]
for u in r['target']:
    if u not in units:units.append(u)
    cipher.append(units.index(u))
key=[alphabet.index(u) for u in units]
cfg=dict(ciphertext=cipher,visible_symbols=len(key),plaintext_alphabet=alphabet,words=model['words'],rules=rules,max_states=10000,max_edges=100000,key_phase_seconds=120,relax_phase_seconds=60,relax_max_edges=1000000,relax_max_states=10000,max_passes=8)
dump(data/'search_input.json',cfg);dump(out/'reference_truth.json',dict(case=r['case'],block_ordinal=r['block_ordinal'],group_id=r['group_id'],quality_stratum=r['quality_stratum'],source_layer_stratum=r['source_layer_stratum'],plaintext_unit_stream=r['target'],provider_unit_words=r['words'],reference_visible_key=key,E734_known_map_expected_count=q['result']['count'],source_role='ALREADY_EXPOSED_TRAIN_ARTIFICIAL_CIPHER_CONTROL',no_native_key=True))
receipt=dict(utc=datetime.now(timezone.utc).isoformat(),status='SELECTED_FIRST_FIXED_FRESH_CRITERIA',case=r['case'],block_ordinal=r['block_ordinal'],group_id=r['group_id'],excluded_groups=excluded,excluded_case=0,unit_length=len(cipher),visible_symbols=len(key),known_map_expected_count=q['result']['count'],fallback=False,before_worker_implementation=True);dump(out/'selection_receipt.json',receipt)
paths=[(data/'search_input.json').as_posix(),(out/'reference_truth.json').as_posix(),(out/'selection_receipt.json').as_posix()];dump(Path('data/metadata/E745_case_freeze.json'),dict(utc=datetime.now(timezone.utc).isoformat(),before_workers=True,bindings={p:sha(p) for p in paths}));print({k:v for k,v in receipt.items() if k not in ('group_id','excluded_groups')})
