from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
p=load('data/metadata/LR077_preregistration.json');verify_bindings(p['bindings']);check_guard('LR077_EXACT_DIRECTORY_DELIVERY')
e='literature/raw/LR077/open_05_representation.json';representation=load(e)
url='https://raw.githubusercontent.com/OpenITI/RELEASE/refs/heads/master/data/0646IbnBaytarAndalusi/0646IbnBaytarAndalusi.JamicLiMufradat/0646IbnBaytarAndalusi.JamicLiMufradat.JK009278-ara1'
assert url in representation
paths=[e,'literature/raw/LR077/directory_fetch/body.html','results/LR077_directory_fetch.json','tools/prepare_LR077_text_request.py','tools/fetch_LR077_text.py']
dest=Path('data/metadata/LR077_text_request_freeze.json');assert not dest.exists()
dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),before_text_download=True,
 advertised_url=url,exact_filename=p['version_uri'],max_HTTP_GET_hops=2,max_bytes=20971520,
 max_seconds=60,allowed_redirect_hosts=['github.com','raw.githubusercontent.com'],
 bindings={x:sha(x) for x in paths},logical_text_fetch_number=1,no_corpus_admission=True))
