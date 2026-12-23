from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.corpus.public_drive_metadata_rows_v2 import parse
p=load('data/metadata/E558_preregistration.json');verify_bindings(p['bindings']);b=load('data/metadata/E558_request_binding.json');verify_bindings(b['bindings']);check_guard('E558_TWO_F1R_METADATA_LISTINGS');groups=[]
for request,receipt in zip(b['requests'],load('results/E558/request_summary.json')['requests']):
    rows=[]
    if receipt['status']=='METADATA_RETAINED_NO_PAYLOAD':
        assert sha(receipt['raw_path'])==receipt['sha256'];rows=parse(Path(receipt['raw_path']).read_text(encoding='utf8'))
    groups.append(dict(identity=request['identity'],source_label=request['source_label'],metadata_request_status=receipt['status'],observed_rows=rows,partial_listing_possible=True,no_payload_opened=True))
t=Path('results/E558/observed_child_metadata.json');f=Path('data/metadata/E558_observation_freeze.json');assert not t.exists() and not f.exists();matches=[dict(folder=g['identity'],row=r) for g in groups for r in g['observed_rows'] if r.get('f1r_identity_candidate')];dump(t,dict(groups=groups,P1=all(any(r['status']=='SAFE_OBSERVED_DOCUMENT_METADATA' and r['kind']=='NONFOLDER_ROW_FORMAT_UNVERIFIED' for r in g['observed_rows']) for g in groups),P2='PASS_METADATA_CANDIDATE_FOUND' if matches else 'NOT_OBSERVED_IN_PARTIAL_LISTINGS',f1r_metadata_candidates=matches,no_global_absence_or_payload_admission=True));paths=[t.as_posix(),'results/E558/request_summary.json','tools/freeze_E558_inventory.py']+[s.as_posix() for s in Path('literature/raw/E558').rglob('*') if s.is_file()];dump(f,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_metadata_audit=True,bindings={s:sha(s) for s in paths}));print(dict(groups=len(groups),observed_rows=sum(len(g['observed_rows']) for g in groups),f1r_candidates=len(matches)))
