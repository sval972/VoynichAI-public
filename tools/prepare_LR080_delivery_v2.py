from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.research_checkpoint_helpers import registration_commit
verify_bindings(load('data/metadata/LR080_request_freeze.json')['bindings']);d=load('results/LR080/v1/source_fetches.json');assert d['total_bytes']==0 and len(d['requests'])==3
for r in d['requests']:assert r['status']=='NOT_READY' and len(r['hops'])==1 and r['hops'][0]['status'] is None and '10013' in r['hops'][0]['error']['message']
g=load('logs/storage_resume_2026_10_03/LR080_AUTHENTIC_CONTROL_SOURCE_ACQUISITION_guard.json');assert not g['storage_events'] and not g['stop_reason']
source=Path('tools/fetch_LR080_sources.py').read_text(encoding='utf8');new=Path('tools/fetch_LR080_sources_delivery_v2.py');assert not new.exists()
new.write_text(source.replace("base=Path('data/raw/authentic_ciphers/LR080')","base=Path('data/raw/authentic_ciphers/LR080_delivery_v2')").replace("Path('results/LR080/v1/source_fetches.json')","Path('results/LR080/v1/source_fetches_delivery_v2.json')"),encoding='utf8')
paths=['literature/notes/LR080_permission_delivery_amendment_v2.md','tools/prepare_LR080_delivery_v2.py',new.as_posix(),'results/LR080/v1/source_fetches.json','logs/storage_resume_2026_10_03/LR080_AUTHENTIC_CONTROL_SOURCE_ACQUISITION_guard.json'];p=Path('data/metadata/LR080_delivery_v2_freeze.json');assert not p.exists()
dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),before_permission_aware_delivery=True,bindings={x:sha(x) for x in paths},original_pre_HTTP_denials_preserved=True,exact_source_URLs_and_limits_unchanged=True,max_total_logical_requests_with_original=6,no_further_retry=True))
registration_commit('LR080_DELIVERY_V2',paths[:3]+[p.as_posix()],'Register one permission-aware delivery of exact public control sources after pre-HTTP denials')
