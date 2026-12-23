from pathlib import Path
import sys,hashlib,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,local,now,owned,WORKER,scalar,decode
from tools.E841_io import BUNDLED
from tools.E884_io import identity
from tools.project_stream_hash_OP import sha
from tools.E888_io import inventory,preserve
BASE='results/E893/v1';REG='data/metadata/E893_preregistration.json'
def synthetic(p):return local(p).is_relative_to(local(BASE+'/qualification'))
def verify():
 preserve()
 for name in ['preregistration','code_freeze']:
  for p,h in read('data/metadata/E893_'+name+'.json')['bindings'].items():assert sha(p)==h,p
 r=read(REG)
 for s in [r['font_source'],r['weight_source'],*r['sources']]:assert identity(local(s['path']),r['weight_source']['source_byte_cap']if s is r['weight_source']else r['source_byte_cap'])=={k:s[k] for k in ['bytes','SHA256']}
 for f in read('data/metadata/E893_code_freeze.json')['runtime_files']:assert identity(Path(f['path']))['SHA256']==f['sha256']
 from tools.E874_path_producer import record_path
 for p in r['profiles']:
  for label,cap in [('METADATA',2**21),('RECORD',2**24)]:
   src=record_path(p,os.path.relpath(p[label+'_path'],p['direct_site']));assert src.stat().st_size<=cap and hashlib.sha256(src.read_bytes()).hexdigest()==p[label+'_SHA256']
 for asset in r['assets']:
  p=Path(asset['path']);assert p.stat().st_size==asset['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==asset['SHA256']
def assert_permit():
 f=read('data/metadata/E893_code_freeze.json');tag=f['completed_freeze_guard_tag'];p=read(BASE+'/launch_permit.json');g=read('logs/storage_resume_2026_10_03/OP_E893_launch_gate_v1_guard.json');assert p['code_freeze_sha256']==sha('data/metadata/E893_code_freeze.json') and p['freeze_guard_sha256']==sha('logs/storage_resume_2026_10_03/'+tag+'_guard.json') and g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason'] and p['creator_pid']==g['worker_pid'] and g['started_utc']<=p['utc']<=g['finished_utc']<now()
def expected_tokens(reg):
 from tools.E883_reference import asset_table,encode
 asset=next(a for a in reg['assets']if a['name']=='open_clip/bpe_simple_vocab_16e6.txt.gz');definition=asset_table(Path(asset['path']).read_bytes(),asset['SHA256'],'67603cfda2e032ad77b5f8808af37789d590db664b26df8705d2bf8b3c553fc8');strings=[v['candidate_prompt']for v in reg['design']['items']];return encode(strings,definition,77)
