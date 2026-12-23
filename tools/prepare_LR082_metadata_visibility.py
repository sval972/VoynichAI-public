from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/LR082_preregistration.json')['bindings']);d=load('results/LR082/v1/WEB/web_call_01.json');assert len(d['args']['click'])==3;assert not Path('data/raw/authentic_ciphers/LR082_manifests').exists()
paths=['literature/notes/LR082_metadata_visibility_addendum.md','tools/prepare_LR082_metadata_visibility.py','results/LR082/v1/WEB/web_call_01.json'];p=Path('data/metadata/LR082_metadata_visibility_amendment.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},original_max_metadata_opens=6,amended_max_metadata_opens=8,current_opens=3,before_additional_metadata_opens_and_raw_acquisition=True,raw_source_and_request_limits_unchanged=True))
