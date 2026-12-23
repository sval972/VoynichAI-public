from pathlib import Path
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
out={}
for old,new in [('prepare_E257_frozen_multistart_escape.py','prepare_E260_balanced_profile_multistart.py'),('run_E257_frozen_multistart_escape.py','run_E260_balanced_profile_multistart.py'),('verify_E257_frozen_multistart_escape.py','verify_E260_balanced_profile_multistart.py')]:
    p=Path('tools')/old;t=p.read_text(encoding='utf-8').replace('results/E257/v1','results/E260/v1').replace('E257_preregistration.json','E260_preregistration.json').replace('E257_actual_starts_freeze.json','E260_actual_starts_freeze.json').replace("['candidate_models']['EN']","['candidate_models']['LA']").replace("['EN']['3']","['LA']['3']").replace("['EN']['initial_keys']","['LA']['initial_keys']")
    if old.startswith('prepare'):
        t=t.replace("common=starts(23,32,reg['namespace'])","common=load('results/E257/v1/common_new_starts.json');assert common==starts(23,32,reg['namespace'])").replace("registration_commit('E257_starts'","registration_commit('E260_starts'")
    if old.startswith('verify'):
        t=t.replace("assert [z['selected_plaintext'] for z in known]==tr['truth_streams'];chosenmetric=", "knownerrors=sum(edit(a,b) for a,b in zip(tr['truth_streams'],[z['selected_plaintext'] for z in known]));chosenmetric=")
        t=t.replace("chosen_metrics=chosenmetric,chosen_kind=","known_key_wrongprofile_errors=knownerrors,chosen_metrics=chosenmetric,chosen_kind=")
    dest=Path('tools')/new;assert not dest.exists();ast.parse(t);dest.write_text(t,encoding='utf-8');out[dest.as_posix()]=dict(source=p.as_posix(),source_sha256=sha(p),output_sha256=sha(dest))
p=Path('data/metadata/E260_wrapper_provenance.json');assert not p.exists();dump(p,dict(before_new_trials=True,new_wrappers=out,preserved_all_E257_files=True,wrongprofile_truekey_reading_not_assumed_exact=True));print(dict(status='prepared',wrappers=3))
