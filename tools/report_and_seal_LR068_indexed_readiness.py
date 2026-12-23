from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
bindings={}
for p in ['data/metadata/LR068_preregistration.json','data/metadata/LR068_output_freeze.json']:bindings.update(load(p)['bindings'])
verify_bindings(bindings);check_guard('LR068_INDEXED_DOCUMENTARY_BUDGET_AUDIT');a=load('results/LR068/v1/independent_index_budget_audit.json');assert all(a[k] for k in ['P1','P2','P3','P4']);dump(Path('results/LR068/retention_validation.json'),dict(status='pass_preserved_empty_primary_search_and_no_leaf_admission',queries=3,page_opens=0,images=0,views=0,H012_untested=True));print(seal('LR068','reports/LR068_JAINA_INDEXED_DOCUMENTARY_READINESS_REPORT.md','LR068three fixed primary-source index searches return no results; zero page opens/images/views, no text leaf admitted and H012untested.',['literature/raw/LR068_index_search.json'],'Indexed documentary readiness only; absence of search results is not evidence against script/leaf existence',bindings))
