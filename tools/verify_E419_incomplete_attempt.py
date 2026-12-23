from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E419_preregistration.json');verify_bindings(p['bindings']);r=Path('results/E419/v1');s=load(r/'producer_summary.json');f=load(r/'failure.json');rec=load(r/'receipts.json');req=load(r/'requests.json');g=load('logs/storage_resume_2026_10_03/E419_EXACT_BYTES_guard.json')
assert s['status']=='incomplete' and s['total_bytes_written']==0 and s['assets_verified']==0 and s['http_requests']==1
assert len(req)==len(rec)==1 and req[0]['url']==p['assets'][0]['url'] and rec[0]['asset']==p['assets'][0] and rec[0]['status']=='attempt_started'
assert f['type']=='URLError' and 'handshake operation timed out' in f['message'] and f['partial_files']==[]
assert g['worker_returncode']==1 and not g['storage_events'] and not g['stop_reason']
for a in p['assets']:
    q=Path(a['path']);assert not q.exists() and not q.with_name(q.name+'.partial').exists()
dump(r/'incomplete_independent_audit.json',dict(status='pass',acquisition_status='INCOMPLETE',predictions={'A1':'NOT_EVALUATED','A2':'NOT_EVALUATED','A3':'PASS','A4':'PASS'},source_or_package_negative_inference=False,physical_faults=False,raw_bytes_received=0))
print('E419 incomplete attempt independently retained')
