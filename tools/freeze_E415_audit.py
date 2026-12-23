from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
from tools.research_checkpoint_helpers import registration_commit
paths=['tools/verify_E415_source_route_qualification.py','data/metadata/E415_preregistration.json']+[p.as_posix() for p in Path('results/E415/v1').rglob('*') if p.is_file()];p=Path('data/metadata/E415_audit_freeze_v1.json');assert not p.exists();dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={v:sha(v) for v in paths},producer_summary_seen_before_auditor_design=True,independent_forward_dictionary_encoding_oracle=True,maximum_phase_seconds=300));registration_commit('E415_AUDIT_V1',paths+[p.as_posix(),'tools/freeze_E415_audit.py'],'Freeze forward codebook-key dictionary rendering oracle and every route-answer audit');print('E415 audit frozen')
