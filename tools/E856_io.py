from pathlib import Path
import hashlib,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,local,sha,now,owned,WORKER,scalar
from tools.E841_io import BUNDLED
BASE='results/E856/v1';REG='data/metadata/E856_preregistration.json'
def verify():
 for name in ['preregistration','code_freeze']:
  for p,h in read('data/metadata/E856_'+name+'.json')['bindings'].items():assert sha(p)==h,p
 for f in read('data/metadata/E856_code_freeze.json')['runtime_files']:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256']
 from tools.E856_runtime_identity import identify
 current=identify();identities=read('data/metadata/E856_code_freeze.json')['module_identities'];assert current in identities,'runtime module origins differ'
def synthetic(p):return local(p).is_relative_to(local(BASE+'/qualification'))
def bundle():
 reg=read(REG);obs={}
 for scope,pages in [('E853',[9,12,15]),('E854',[18,21,24,27,30])]:
  for n in pages:obs[str(n)]=read(f'results/{scope}/v1/observations/{n:02}_observation.json')['observation']
 return dict(observations=obs,pairs=read('data/metadata/E853_pair_inventory.json')['pairs']+read('data/metadata/E854_pair_inventory.json')['pairs'],frame_audits={s:read(f'results/{s}/v1/work/pre_view_audit.json')['pages'] for s in ['E853','E854']},registered_source_hashes=reg['bindings'],prior_E853_P2=read('results/E853/v1/independent_audit.json')['P2'],E854_P2=read('results/E854/v1/independent_audit.json')['P2'])

def assert_launch_permit():
 p=read(BASE+'/launch_permit.json');g=read('logs/storage_resume_2026_10_03/OP_E856_launch_gate_v1_guard.json');assert p['code_freeze_sha256']==sha('data/metadata/E856_code_freeze.json') and p['freeze_guard_sha256']==sha('logs/storage_resume_2026_10_03/OP_E856_freeze_v1_guard.json') and g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason'] and p['creator_pid']==g['worker_pid'] and g['started_utc']<=p['utc']<=g['finished_utc']<now()
