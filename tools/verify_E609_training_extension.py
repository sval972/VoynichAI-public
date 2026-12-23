from pathlib import Path
import sys,runpy
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for p in ['data/metadata/E609_preregistration.json','data/metadata/E609_output_freeze.json']:verify_bindings(load(p)['bindings'])
for r in load('results/E609/v1/source_derivation_receipts.json'):
    assert sha(r['source'])==r['source_sha256'] and sha(r['generated'])==r['generated_sha256'] and Path(r['source']).read_text(encoding='utf8').replace('E599','E609')==Path(r['generated']).read_text(encoding='utf8')
runpy.run_path('cache/E609_generated/verify_E609_training_extension_derived.py',run_name='__main__');old=load('results/E599/v1/selection.json');new=load('results/E609/v1/selection.json');assert new['selected_words'][:6]==old['selected_words'] and len(new['selected_words'])==12
for field in ['ranking','selection_ledger','membership','cohort_loci']:assert old[field]==new[field]
prior={(r['source'],r['word']):r for r in load('results/E599/v1/source_option_routes.json')};current={(r['source'],r['word']):r for r in load('results/E609/v1/source_option_routes.json')};assert len(current)==24 and all(current[k]==v for k,v in prior.items());a=load('results/E609/v1/independent_shared_selection_route_audit.json');assert all(a[k] for k in ['P1','P2','P3','P4','P5']);dump(Path('results/E609/v1/independent_extension_prefix_audit.json'),dict(status='pass_extended_TRAIN_selection_routes_and_literal_prefix_identity',P1=True,P2=True,P3=True,P4=True,P5=True,previous_six=old['selected_words'],new_six=new['selected_words'][6:],cumulative_additional_types=new['selected_words'],source_records=24,all_routes_complete=all(r['complete'] for r in a['source_routes']),no_native_cipher_result=True));print(dict(status='AUDITED_EXTENSION',new_six=new['selected_words'][6:]))
