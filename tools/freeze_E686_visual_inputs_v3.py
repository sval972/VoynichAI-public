from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E686_manifest_v3_repair_freeze.json')['bindings']);check_guard('E686_FIXED_VIEW_MANIFEST_V3');paths=[p.as_posix() for p in Path('results/E686/v1/VIEWS_V2').iterdir() if p.is_file()]+['data/raw/external_herbals/E686_LJS62_f1r/receipt.json','tools/freeze_E686_visual_inputs_v3.py'];assert len(paths)==8;dest=Path('data/metadata/E686_visual_input_freeze_v3.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},before_any_visual_observation=True,raw_master_sha256=load('data/raw/external_herbals/E686_LJS62_f1r/receipt.json')['sha256']))
