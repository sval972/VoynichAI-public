from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for name in ['preregistration','primary_lookup_amendment_v2']:verify_bindings(load('data/metadata/LR072_'+name+'.json')['bindings'])
paths=[x.as_posix() for x in Path('literature/raw').glob('LR072_*.json')];assert len(paths)==5;target=Path('data/metadata/LR072_source_freeze.json');assert not target.exists();dump(target,dict(created_utc=datetime.now(timezone.utc).isoformat(),before_literature_receipt_audit=True,bindings={x:sha(x) for x in paths},search_queries=3,primary_opens=3,images=0,source_format='Exact parsed tool representations; not raw HTTP or PDF bytes',original_query_and403_open_preserved=True,venue_corrected_by_primary_metadata_to_CP2016=True))
