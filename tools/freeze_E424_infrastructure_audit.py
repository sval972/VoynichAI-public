from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import registration_commit
assert load('results/E424/v1/producer_summary.json')['status']=='pass';p=Path('data/metadata/E424_audit_freeze_v1.json');assert not p.exists()
paths=['tools/verify_E424_reader_build_resolution.py','tools/freeze_E424_infrastructure_audit.py','data/metadata/E424_preregistration.json']+[z.as_posix() for z in Path('results/E424/v1').rglob('*') if z.is_file()]
dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={z:sha(z) for z in paths},audit_after_infrastructure_outcomes=True,no_new_scientific_criterion=True,scope='Built wheel source bytes/planned dependency graph/inherited metadata and stage receipts, no model function'))
registration_commit('E424_AUDIT_V1',paths+[p.as_posix()],'Freeze completed build/resolution outputs and independent infrastructure audit before import qualification');print('E424 infrastructure outputs frozen')
