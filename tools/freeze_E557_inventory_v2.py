from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.corpus.public_drive_metadata_rows_v2 import parse
verify_bindings(load('data/metadata/E557_v2_binding.json')['bindings']);p=load('data/metadata/E557_preregistration.json');verify_bindings(p['bindings']);b=load('data/metadata/E557_request_binding.json');verify_bindings(b['bindings']);check_guard('E557_FOUR_METADATA_LISTINGS');groups=[]
for request,receipt in zip(b['requests'],load('results/E557/request_summary.json')['requests']):
    rows=[]
    if receipt['status']=='METADATA_RETAINED_NO_PAYLOAD':
        assert sha(receipt['raw_path'])==receipt['sha256'];rows=parse(Path(receipt['raw_path']).read_text(encoding='utf8'))
    groups.append(dict(identity=request['identity'],source_label=request['source_label'],metadata_request_status=receipt['status'],observed_rows=rows,partial_listing_possible=True,no_payload_opened=True))
t=Path('results/E557/observed_child_metadata.json');f=Path('data/metadata/E557_observation_freeze.json');assert not t.exists() and not f.exists();matches=[dict(folder=g['identity'],row=r) for g in groups for r in g['observed_rows'] if r.get('f1r_identity_candidate')];dump(t,dict(groups=groups,P2='PASS_METADATA_CANDIDATE_FOUND' if matches else 'NOT_OBSERVED_IN_PARTIAL_LISTINGS',f1r_metadata_candidates=matches,no_global_absence_or_payload_admission=True));paths=[t.as_posix(),'results/E557/request_summary.json','tools/freeze_E557_inventory.py']+[s.as_posix() for s in Path('literature/raw/E557').rglob('*') if s.is_file()];dump(f,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_metadata_audit=True,bindings={s:sha(s) for s in paths}));print(dict(groups=len(groups),observed_rows=sum(len(g['observed_rows']) for g in groups),f1r_candidates=len(matches)))
