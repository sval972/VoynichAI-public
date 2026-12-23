from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E553_asset_stage_binding.json')['bindings']);check_guard('E553_EXACT_ADDITIONAL_TRAIN_ASSETS');target=Path('data/metadata/E553_asset_output_binding.json');assert not target.exists();paths=[s.as_posix() for s in Path('results/E553/assets').rglob('*') if s.is_file()]+[s.as_posix() for s in Path('data/raw/E553_additional_TRAIN').rglob('*') if s.is_file()]+['data/metadata/E553_source_acquisition_exposure.json'];dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_selected_byte_audit_or_native_decode=True,raw_binaries_locally_preserved_hash_references_not_staged=True,bindings={s:sha(s) for s in paths}))
