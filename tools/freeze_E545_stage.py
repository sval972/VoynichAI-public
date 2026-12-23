from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
stage=sys.argv[1];assert stage in ['headers','selected'];p=load('data/metadata/E545_preregistration.json');verify_bindings(p['bindings']);check_guard('E545_VERIFIED_SOURCE_HEADER_INVENTORY' if stage=='headers' else 'E545_EXACT_TRAIN_FILE_METADATA');target=Path('data/metadata/E545_header_output_binding.json' if stage=='headers' else 'data/metadata/E545_selected_output_binding.json');assert not target.exists();paths=[s for s in Path('results/E545/v1').rglob('*') if s.is_file()]
if stage=='selected':paths.append(Path(load('results/E545/v1/selected_file_byte_receipt.json')['raw_path']))
dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_stage_independent_audit=True,bindings={s.as_posix():sha(s) for s in paths}))
