from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
bindings={}
for p in ['data/metadata/LR066_preregistration.json','data/metadata/LR066_output_freeze.json']:bindings.update(load(p)['bindings'])
verify_bindings(bindings);check_guard('LR066_INDEPENDENT_DOCUMENTARY_BUDGET_AUDIT');a=load('results/LR066/v1/independent_readiness_budget_audit.json');assert all(a[k] for k in ['P1','P2','P3','P4']) and a['role_admission']=='NOT_READY';dump(Path('results/LR066/retention_validation.json'),dict(status='pass_preserved_documentary_access_failure',page_opens=2,images=0,views=0,first_text_leaf='NOT_READY',no_language_inference=True));print(seal('LR066','reports/LR066_JAINA_TEXT_LEAF_READINESS_REPORT.md','LR066 preserves two failed catalog/object opens, no text-leaf admission and zero images/views. H012 remains untested; separate delivery check may follow.',['literature/raw/LR066_catalog_open.json','literature/raw/LR066_object_open.json'],'Bounded primary catalog access/readiness; no handwriting or language inference',bindings))
