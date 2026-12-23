"""Scoped metadata IO and pre-access committed-release gate."""
from pathlib import Path
import sys,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,local,now,owned,WORKER,scalar,decode
from tools.E896_common import sha
from tools.E841_io import BUNDLED,PDFINFO
BASE='results/E908/v1';PDF='data/raw/asset_bytes/E907/0_entity.bin';XML='data/raw/asset_bytes/E907/1_entity.bin'
REG='data/metadata/E908_preregistration.json';FREEZE='data/metadata/E908_code_freeze.json'
FIXTURES=[f'results/E847/v1/qualification/v2/count_{n}.pdf'for n in [20,21,22]]
def synthetic(out):return local(out).is_relative_to(local(BASE+'/qualification'))
def guard(tag):
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json')
 assert g['worker_returncode']==0 and not g['storage_events']and not g['stop_reason'];return g
def verify():
 for n in [REG,FREEZE]:
  for p,h in read(n)['bindings'].items():assert sha(p)==h,p
 for f in read(FREEZE)['runtime_files']:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256'],f['path']
def permit():
 verify();f=read(FREEZE);p=read(BASE+'/launch_permit.json');g=guard('OP_E908_launch_gate_v1')
 assert p['creator_pid']==g['worker_pid']and p['freeze_SHA256']==sha(FREEZE)
 assert p['freeze_guard_SHA256']==sha('logs/storage_resume_2026_10_03/'+f['completed_freeze_guard_tag']+'_guard.json')
def sources(out,pdf,xml):
 if synthetic(out):
  assert pdf in FIXTURES or local(pdf).is_relative_to(local(BASE+'/qualification'))
  assert local(xml).is_relative_to(local(BASE+'/qualification'))
 else:
  assert out==BASE+'/run'and pdf==PDF and xml==XML;permit()
