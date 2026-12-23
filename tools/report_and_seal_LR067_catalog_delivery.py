from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
bindings={}
for p in ['data/metadata/LR067_preregistration.json','data/metadata/LR067_output_freeze.json']:bindings.update(load(p)['bindings'])
verify_bindings(bindings);check_guard('LR067_DIRECT_PUBLIC_CATALOG_DELIVERY');check_guard('LR067_INDEPENDENT_CATALOG_DELIVERY_AUDIT');a=load('results/LR067/v1/independent_catalog_delivery_audit.json');assert all(a[k] for k in ['P1','P2','P3','P4']) and a['decision']=='NOT_READY_SOURCE_ACCESS';dump(Path('results/LR067/retention_validation.json'),dict(status='pass_preserved_HTTP200_challenge_and_documentary_refusal',requests=1,images=0,views=0,H012_untested=True));print(seal('LR067','reports/LR067_JAINA_DIRECT_CATALOG_DELIVERY_REPORT.md','LR067 one direct catalog GET returns HTTP200Anubis challenge, not catalog contents; raw7462bytes preserved, zero images/views, no text leaf admitted.',[s.as_posix() for s in Path('literature/raw/LR067').iterdir() if s.is_file()],'Bounded direct source delivery and documentary readiness only; no glyph/ancestry inference',bindings))
