from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
bindings={}
for p in ['data/metadata/LR070_preregistration.json','data/metadata/LR070_output_freeze.json']:bindings.update(load(p)['bindings'])
verify_bindings(bindings);check_guard('LR070_VISIBLE_CATALOG_RECEIPT_AUDIT');a=load('results/LR070/v1/independent_browser_readiness_receipt_audit.json');assert all(a[k] for k in ['P1','P2','P3','P4']);dump(Path('results/LR070/retention_validation.json'),dict(status='pass_visible_catalog_but_no_exact_text_leaf',catalog_visible=True,new_navigations=1,state_reads=3,manuscript_images=0,native_views=0,new_bibliographic_lead='Keith1903item44p22',H012_untested=True));print(seal('LR070','reports/LR070_NORMAL_BROWSER_CATALOG_READINESS_REPORT.md','LR070normal browser obtains visible catalog, no exact body folio; Keith1903item44p22is a documentary lead. One navigation/three text reads, zero manuscript images, H012untested.',['literature/raw/LR070_catalog_visible_text.json'],'Ordinary browser documentary delivery/readiness only; no image or script comparison',bindings))
