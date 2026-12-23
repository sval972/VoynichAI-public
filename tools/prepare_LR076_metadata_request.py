from pathlib import Path
import sys
from datetime import datetime,timezone
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/LR076_preregistration.json')['bindings'])
url='https://github.com/OpenITI/RELEASE/raw/refs/heads/master/metadata/OpenITI_metadata_2025-1-9.tsv'
assert url in load('literature/raw/LR076/open_03_representation.json')
paths=['tools/fetch_LR076_metadata.py','tools/prepare_LR076_metadata_request.py','literature/raw/LR076/open_01_representation.json','literature/raw/LR076/open_02_representation.json','literature/raw/LR076/open_03_representation.json']
p=Path('data/metadata/LR076_metadata_request_amendment_v2.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),before_any_ordinary_fetch=True,reason='Advertised11.5MBmetadata exceeds web-reader4MBlimit. Define one ordinary logical fetch with at most two HTTPS GET hops for a standard advertised GitHub raw-file redirect; disclose actual hop count. No retry/auth/access bypass or extra source.',bindings={x:sha(x) for x in paths},advertised_url=url,max_logical_fetches=1,max_HTTP_GET_hops=2,max_bytes=26214400,max_seconds=60,allowed_redirect_hosts=['github.com','raw.githubusercontent.com'],exact_filename='OpenITI_metadata_2025-1-9.tsv'))
