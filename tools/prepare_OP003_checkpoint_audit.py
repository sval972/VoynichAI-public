from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
eids=['E'+str(i) for i in range(692,709)]+['LR'+str(i).zfill(3) for i in range(85,92)];manifests=['results/'+eid+'/report_artifact_manifest.json' for eid in eids];assert len(manifests)==24
paths=manifests+['tools/audit_OP003_resume_checkpoint.py','tools/prepare_OP003_checkpoint_audit.py'];dest=Path('data/metadata/OP003_scoped_resume_audit.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),manifests=manifests,bindings={p:sha(p) for p in paths},purpose='Final operational source/artifact integrity check, selected continuation only, not a new scientific experiment'))
receipt='logs/E706_registration_commit.json';clarification=Path('data/metadata/OP003_E706_registration_receipt_clarification.json');assert not clarification.exists();assert load(receipt)['before_model_fitting_or_outcomes'] is True
dump(clarification,dict(original_receipt=receipt,original_receipt_sha256=sha(receipt),original_flag_preserved=True,scope='Retrospective internal v0.14 synthesis',clarification='Generic registration helper flag before_model_fitting_or_outcomes is not a factual timing claim about already completed E692–705 outcomes. E706 protocol/preregistration explicitly state retrospective synthesis; registration precedes numerical prose instantiation only. No new fitting or blind evaluation occurred.',original_protocol='experiments/E706_INTERNAL_V014_SYNTHESIS_PROTOCOL.md',original_protocol_sha256=sha('experiments/E706_INTERNAL_V014_SYNTHESIS_PROTOCOL.md'),no_scientific_result_changed=True))
print(dict(checkpoints=len(manifests),operational_only=True))
