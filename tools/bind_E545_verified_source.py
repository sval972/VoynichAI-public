from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
p=load('data/metadata/E545_preregistration.json');verify_bindings(p['bindings']);assert load('results/E545/qualification/summary.json')['status']=='pass';assert load('results/E532/v3/independent_chunk_full_source_audit.json')['status']=='pass';source=load('results/E532/v3/ready_source_manifest.json');f=load('data/metadata/E532_output_binding_v3.json');check_guard(f['completed_source_guard']);assert source['status']=='VERIFIED_COMPRESSED_SOURCE_ONLY';paths=['results/E532/v3/ready_source_manifest.json','results/E532/v3/independent_chunk_full_source_audit.json','data/metadata/E532_output_binding_v3.json','results/E545/qualification/summary.json'];target=Path('data/metadata/E545_verified_source_binding.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_archive_header_access=True,bindings={s:sha(s) for s in paths},archive_path=source['raw_path'],archive_sha256=source['sha256'],archive_bytes=source['bytes'],source_completed_guard=f['completed_source_guard']))
