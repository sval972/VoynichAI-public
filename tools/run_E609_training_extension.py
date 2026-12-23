from pathlib import Path
import sys,runpy
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E609_preregistration.json')['bindings']);generated=Path('cache/E609_generated');generated.mkdir(exist_ok=False);receipts=[]
for action in ['run','verify']:
    original=Path('tools')/(action+'_E599_training_words.py');target=generated/(action+'_E609_training_extension_derived.py');text=original.read_text(encoding='utf8');assert 'E599' in text;target.write_text(text.replace('E599','E609'),encoding='utf8');receipts.append(dict(source=original.as_posix(),source_sha256=sha(original),generated=target.as_posix(),generated_sha256=sha(target),literal_substitution=['E599','E609']))
runpy.run_path(receipts[0]['generated'],run_name='__main__');old=load('results/E599/v1/selection.json');new=load('results/E609/v1/selection.json');assert new['selected_words'][:6]==old['selected_words'] and len(new['selected_words'])==12
for field in ['ranking','selection_ledger','membership','cohort_loci']:assert new[field]==old[field]
dump(Path('results/E609/v1/source_derivation_receipts.json'),receipts);dump(Path('results/E609/v1/extension_identity.json'),dict(previous_six=old['selected_words'],new_six=new['selected_words'][6:],cumulative_additional_types=new['selected_words'],cohort_and_ranking_unchanged=True,already_exposed_TRAIN_ranks_not_fresh_holdout=True,original_six_remain_separate=True));print(load('results/E609/v1/extension_identity.json'))
