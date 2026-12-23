from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
bindings={}
for name in ['preregistration','primary_lookup_amendment_v2','source_freeze']:bindings.update(load('data/metadata/LR072_'+name+'.json')['bindings'])
verify_bindings(bindings);check_guard('LR072_PRIMARY_PRIOR_ART_RECEIPT_AUDIT');a=load('results/LR072/independent_source_receipt_audit.json');assert all(a[k] for k in ['P1','P2','P3','P4','P5']);dump(Path('results/LR072/retention_validation.json'),dict(status='pass_bounded_primary_table_constraint_prior_art',all_complete=True,queries=3,opens=3,images=0,Regin_full_paper_not_accessed=True,no_novelty_or_new_native_claim=True));paths=[x.as_posix() for x in Path('literature/raw').glob('LR072_*.json')];print(seal('LR072','reports/LR072_SUPPORT_TABLE_PRIOR_ART_REPORT.md','LR072primary Compact-Table/auto-tabling context and Regin abstract distinguish standard methods from our implementation;3queries/3opens/0images, venue amendment andPDF403preserved.',paths,'Bounded primary prior-art review, partial delivery explicit; no native model or novelty claim',bindings))
