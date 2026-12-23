from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
def select(rows,inverse):
    groups={r['group_id'] for r in rows if r['case'] in (0,2)}
    for r in sorted(rows,key=lambda r:(r['case'],r['block_ordinal'])):
        if r['case'] in (0,2) or r['group_id'] in groups:continue
        if r['disposition']=='READY' and not r['identity'] and int(r['actual']['count'])>0 and 40<=len(r['target'])<=120 and 12<=len(set(r['target']))<=22 and inverse[r['case'],r['block_ordinal']]['status']=='EXACT':return r,sorted(groups)
    return None,sorted(groups)
if __name__=='__main__':
    verify_bindings(load('data/metadata/E749_preregistration.json')['bindings']);verify_bindings(load('data/metadata/E749_selection_code_freeze.json')['bindings'])
    from tests.test_E749_case_selector import TestE749Selector
    import unittest,io
    out=Path('results/E749/v1');data=Path('data/processed/E749');assert not out.exists() and not data.exists();out.mkdir(parents=True);data.mkdir(parents=True)
    stream=io.StringIO();t=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(TestE749Selector));dump(out/'selection_tests.json',dict(all_complete=t.wasSuccessful(),tests=t.testsRun,output=stream.getvalue()));assert t.wasSuccessful()
    rows=readgz('results/E732/v1/block_consistency.jsonl.gz');inv={(q['case'],q['block_ordinal']):q for q in readgz('results/E734/v1/inverse_queries.jsonl.gz') if q.get('scope')=='EXPOSED_TRAIN_TYPES_ORACLE' and q.get('target_kind')=='ACTUAL'};r,excluded=select(rows,inv)
    if r is None:dump(out/'selection_receipt.json',dict(status='NOT_READY_NO_FRESH_CASE',fallback=False,excluded_groups=excluded));raise SystemExit(0)
    model=load('results/E743/v1/presentation_input.json');inventory=load('results/E732/v1/compiled_inventory.json');rules=[{k:rr[k] for k in ('id','u','v','w')} for rr in inventory['rules']];assert Counter(tuple(rr[k] for k in ('u','v','w')) for rr in rules)==Counter(map(tuple,model['triples'])) and inventory['alphabet']==model['alphabet']
    names=[];cipher=[]
    for u in r['target']:
        if u not in names:names.append(u)
        cipher.append(names.index(u))
    key=[model['alphabet'].index(u) for u in names];count=inv[r['case'],r['block_ordinal']]['result']['count']
    dump(data/'search_input.json',dict(ciphertext=cipher,visible_symbols=len(key),plaintext_alphabet=model['alphabet'],words=model['words'],rules=rules,max_known_states=10000,max_known_edges=100000,known_seconds=120,relax_states=10000,relax_edges=1000000,relax_seconds=90,max_variables=1100000,max_clauses=8000000,compile_encode_seconds=180,solver_seconds=120,solver_conflicts=1000000))
    dump(out/'reference_truth.json',dict(case=r['case'],block_ordinal=r['block_ordinal'],group_id=r['group_id'],quality_stratum=r['quality_stratum'],source_layer_stratum=r['source_layer_stratum'],plaintext_unit_stream=r['target'],provider_unit_words=r['words'],reference_visible_key=key,E734_expected_count=count,source_role='ALREADY_EXPOSED_TRAIN_CONSTRUCTED_CONTROL',no_native=True))
    receipt=dict(utc=datetime.now(timezone.utc).isoformat(),status='SELECTED_FIRST_FIXED_FRESH_CRITERIA',case=r['case'],block_ordinal=r['block_ordinal'],group_id=r['group_id'],excluded_cases=[0,2],excluded_groups=excluded,unit_length=len(cipher),visible_symbols=len(key),known_map_expected_count=count,fallback=False,before_workers=True);dump(out/'selection_receipt.json',receipt)
    paths=[(data/'search_input.json').as_posix(),(out/'reference_truth.json').as_posix(),(out/'selection_receipt.json').as_posix()];dump(Path('data/metadata/E749_case_freeze.json'),dict(utc=datetime.now(timezone.utc).isoformat(),before_worker_implementation=True,bindings={p:sha(p) for p in paths}));print({k:v for k,v in receipt.items() if k not in ('group_id','excluded_groups')})
