from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
bindings={}
for p in ['data/metadata/LR069_preregistration.json','data/metadata/LR069_output_freeze.json']:bindings.update(load(p)['bindings'])
verify_bindings(bindings);check_guard('LR069_PRIMARY_CODE_THEORY_RECEIPT_AUDIT');a=load('results/LR069/v1/independent_prior_art_receipt_audit.json');assert all(a[k] for k in ['P1','P2','P3','P4']);dump(Path('results/LR069/retention_validation.json'),dict(status='pass_bounded_primary_code_theory_scope_review',opens=3,math_screenshots=0,native_views=0,no_experiment_changes=True,no_novelty_claim=True));print(seal('LR069','reports/LR069_FORMAL_UD_PRIOR_ART_REPORT.md','LR069primary coding-theory review distinguishes prefix/finite-delay/formalUD; no novelty or readable-glyph claim, current native tests unchanged.',['literature/raw/LR069_abstract.json','literature/raw/LR069_fulltext.json','literature/raw/LR069_fulltext_tail.json'],'Bounded primary literature/receipt audit, no mathematical novelty or native result',bindings))
