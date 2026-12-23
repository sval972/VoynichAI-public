from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/LR077_preregistration.json');verify_bindings(p['bindings'])
e='literature/raw/LR077/open_01_representation.json';assert 'Cache miss' in load(e)
paths=[e,'tools/prepare_LR077_directory_delivery.py','tools/fetch_LR077_directory.py']
dest=Path('data/metadata/LR077_directory_delivery_amendment.json');assert not dest.exists()
dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),before_ordinary_directory_request=True,
 reason='Web reader cache miss is not a source HTTP response. Allow one ordinary verified-TLS GET of the identical registered primary directory, counted as the second substantive open. No alternative route, retry, redirect, authentication or bypass; preserve actual status/body.',
 bindings={x:sha(x) for x in paths},url=p['derived_start_url'],max_GETs=1,max_bytes=5242880,max_seconds=30,book_text_fetch_budget_unchanged=True))
