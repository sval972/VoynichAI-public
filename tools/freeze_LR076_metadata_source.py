from pathlib import Path
import sys
from datetime import datetime,timezone
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
p=load('data/metadata/LR076_metadata_request_amendment_v2.json');verify_bindings(p['bindings']);check_guard('LR076_EXACT_PUBLIC_METADATA_FETCH');r=load('results/LR076_metadata_fetch.json');assert r['status']=='COMPLETE_METADATA_BODY' and r['logical_fetches']==1 and r['HTTP_GET_hops']<=2 and r['bytes']<=p['max_bytes'];body=r['hops'][-1]['body'];assert sha(body)==r['hops'][-1]['sha256'];paths=['results/LR076_metadata_fetch.json']+[v['body'] for v in r['hops']];target=Path('data/metadata/LR076_metadata_source_freeze.json');assert not target.exists();dump(target,dict(utc=datetime.now(timezone.utc).isoformat(),before_matching_metadata_rows=True,metadata_body=body,advertised_filename=p['exact_filename'],filename_not_interpreted_as_a_calendar_date=True,bindings={x:sha(x) for x in paths}));print(dict(bytes=Path(body).stat().st_size,header=Path(body).open(encoding='utf-8-sig').readline().rstrip('\n').split('\t')))
