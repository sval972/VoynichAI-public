from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
bindings={}
for path in ['data/metadata/E597_preregistration.json','data/metadata/E597_input_freeze.json','data/metadata/E597_output_freeze.json']:bindings.update(load(path)['bindings'])
verify_bindings(bindings)
for tag in ['E597_READABILITY_INPUT_PREPARATION','E597_CHOSEN_NATIVE_READABILITY','E597_INDEPENDENT_LAYERED_READABILITY_AUDIT']:check_guard(tag)
a=load('results/E597/v1/independent_readability_audit.json');assert all(a[k] for k in ['P1','P2','P3','P4','P5']) and a['complete'] and a['formal_UD_full_extensions_confirmed']==79
dump(Path('results/E597/retention_validation.json'),dict(status='pass_chosen_native_layered_readability',cases=262,by_kind_and_layer=a['by_kind_and_layer'],formal_UD_full_extensions=79,no_entire_key_family_or_language_exclusion=True))
print(seal('E597','reports/E597_LAYERED_NATIVE_READABILITY_REPORT.md','E597 chosen base rules: 78 formal-UD but only four rendered-UD; all six earlier candidate rules rendered-ambiguous. All 79 formal-UD full extensions verified. This diagnoses chosen certificates, not full key families.', ['src/statistics/layered_codebook_readability.py','tests/test_layered_codebook_readability.py','research/notes/E597_LAYERED_READABILITY_PROOF.md'],'Chosen native certificates: formal/transcription readability separately; no global family exclusion',bindings))
