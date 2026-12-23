from pathlib import Path
from datetime import datetime,timezone
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
tag=sys.argv[1];assert re.fullmatch('E532_TWO_REQUEST_BOUNDED_RESUME_V3_[0-9]{3}',tag);g=check_guard(tag);assert g['script']=='tools/resume_E532_bounded_v3.py';verify_bindings(load('data/metadata/E532_final_audit_code_binding_v3.json')['bindings']);verify_bindings(load('data/metadata/E532_preregistration_v3.json')['bindings']);m=load('results/E532/v3/ready_source_manifest.json');assert m['status']=='VERIFIED_COMPRESSED_SOURCE_ONLY';latest=load(sorted(Path('results/E532/v3').glob('supervisor_*_run.json'))[-1]);assert latest['status']=='VERIFIED_COMPRESSED_SOURCE_ONLY'
target=Path('data/metadata/E532_output_binding_v3.json');assert not target.exists();paths=[p for folder in ['results/E532/v1','results/E532/v2','results/E532/v3'] for p in Path(folder).rglob('*') if p.is_file()]
dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_audit=True,completed_source_guard=tag,raw_binary_hash_reference=m['sha256'],raw_binaries_preserved_locally_not_staged_in_Git=True,bindings={p.as_posix():sha(p) for p in paths}))
