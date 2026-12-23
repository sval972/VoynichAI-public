from pathlib import Path
import sys,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,local,sha,now,owned,WORKER,scalar
from tools.E841_io import BUNDLED
BASE='results/E876/v1';REG='data/metadata/E876_preregistration.json'
def synthetic(p):return local(p).is_relative_to(local(BASE+'/qualification'))
def verify():
 r=read(REG);assert local(r['source']).stat().st_size==r['source_bytes']<=r['source_cap']
 for source in [REG,'data/metadata/E876_code_freeze.json']:
  for p,h in read(source)['bindings'].items():assert sha(p)==h,p
 for f in read('data/metadata/E876_code_freeze.json')['runtime_files']:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256']
def assert_permit():
 p=read(BASE+'/launch_permit.json');g=read('logs/storage_resume_2026_10_03/OP_E876_launch_gate_v1_guard.json');assert p['code_freeze_sha256']==sha('data/metadata/E876_code_freeze.json') and p['freeze_guard_sha256']==sha('logs/storage_resume_2026_10_03/OP_E876_freeze_v1_guard.json') and g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason'] and p['creator_pid']==g['worker_pid'] and g['started_utc']<=p['utc']<=g['finished_utc']<now()
def inputs(source):
 if source!=REG:assert synthetic(source);return read(source)['inputs']
 r=read(REG);return {k:r[k] for k in ['source','source_SHA256','source_bytes','metadata_release','source_cap','binding_cap','literal_cap','NUL_device_name','NUL_literal_path','expected_NT_mapping','query_WCHAR_cap','expected_file_type','synthetic_null_write_ascii']}
