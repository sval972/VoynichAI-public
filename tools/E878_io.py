from pathlib import Path
import sys,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,local,sha,now,owned,WORKER
from tools.E841_io import BUNDLED
BASE='results/E878/v1';REG='data/metadata/E878_preregistration.json'
def synthetic(path):return local(path).is_relative_to(local(BASE+'/qualification'))
def verify():
 for path in [REG,'data/metadata/E878_code_freeze.json']:
  for p,h in read(path)['bindings'].items():assert sha(p)==h,p
 for f in read('data/metadata/E878_code_freeze.json')['runtime_files']:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256']
def assert_permit():
 p=read(BASE+'/launch_permit.json');g=read('logs/storage_resume_2026_10_03/OP_E878_launch_gate_v1_guard.json');assert p['code_freeze_sha256']==sha('data/metadata/E878_code_freeze.json') and p['freeze_guard_sha256']==sha('logs/storage_resume_2026_10_03/OP_E878_freeze_v1_guard.json') and g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason'] and p['creator_pid']==g['worker_pid'] and g['started_utc']<=p['utc']<=g['finished_utc']<now()
def data(reg):
 values={}
 for name in ['producer_source','reference_source','inventory_source']:
  p=reg[name];assert local(p).stat().st_size<=reg['input_cap'] and sha(p)==reg['bindings'][p];values[name]=read(p)
 return dict(p=values['producer_source']['value'],q=values['reference_source']['value'],inventory=values['inventory_source']['projection'],sites=reg['ordered_canonical_sites'])
