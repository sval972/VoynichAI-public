from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
bindings={}
for p in ['data/metadata/LR064_preregistration.json','data/metadata/LR064_output_freeze.json']:bindings.update(load(p)['bindings'])
verify_bindings(bindings)
for tag in ['LR064_HISTORICAL_VIEWER_MODULE','LR064_INDEPENDENT_MODULE_AUDIT']:check_guard(tag)
a=load('results/LR064/v1/independent_source_audit.json');assert a['P1'];dump(Path('results/LR064/retention_validation.json'),dict(status='pass_preserved_viewer_source_parameter_not_ready',P1=True,P2=False,bytes=a['bytes'],raw_GETs=1,images=0,no_script_claim=True))
print(seal('LR064','reports/LR064_HISTORICAL_VIEWER_MODULE_REPORT.md','LR064 preserves 541,273 inert bytes of the explicitly linked historical viewer module; receipt checks pass, manifest parameter still NOT READY. No execution/images/shape evidence.',['literature/raw/LR064/viewer_module.body','literature/raw/LR064_web_module_open.json'],'Literal institutional application-source readiness, bounded 24-snippet review',bindings))
