from pathlib import Path
import sys
from datetime import datetime,timezone
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/LR076_metadata_source_freeze.json')['bindings']);paths=['src/corpus/metadata_index_match.py','tests/test_metadata_index_match.py','tools/run_LR076_metadata_match.py'];p=Path('data/metadata/LR076_match_method_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),before_matching_rows=True,bindings={x:sha(x) for x in paths},fixtures=7,source_header_inspected_before_implementation=True,metadata_only=True))
