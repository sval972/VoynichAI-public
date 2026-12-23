"""One full independent pre-view check, then fresh binding checks per intent."""
import os
from tools import E911_io as io
from tools.E911_verify import work
def prepare(rp,folder,dest,synthetic=False):
 if synthetic:assert io.synthetic(rp)and io.synthetic(folder)and io.synthetic(dest)
 else:
  assert rp==io.REG and folder==io.BASE+'/work'and dest==io.BASE+'/independent_pre_view_audit.json';io.permit();io.guard('OP_E911_pipeline_v1')
 w=work(rp,folder);assert w['ready']
 paths={rp,io.read(rp)['source_path'],io.read(rp)['PDF_geometry_producer'],io.read(rp)['PDF_geometry_reference']}
 paths.update(p.relative_to(io.R).as_posix()for p in io.local(folder).rglob('*')if p.is_file())
 if not synthetic:
  paths.update([io.REG,io.FREEZE,io.BASE+'/launch_permit.json','logs/storage_resume_2026_10_03/OP_E911_pipeline_v1_guard.json'])
 io.write(dest,dict(utc=io.now(),creator_pid=os.getpid(),SYNTHETIC=synthetic,ready=True,
  pages=w['pages'],bindings={p:io.sha(p)for p in sorted(paths)},
  independent_full_work_verified_once=True,unchanged_bits_rehashed_before_each_view=True))
 return True
def check(path,synthetic=False):
 if synthetic:assert io.synthetic(path)
 else:
  assert path==io.BASE+'/independent_pre_view_audit.json';io.permit()
 x=io.read(path)
 assert x['SYNTHETIC']is synthetic and x['ready']is True and x['independent_full_work_verified_once']is True
 assert [p['PDF_page']for p in x['pages']]==list(range(25,33))
 for p,h in x['bindings'].items():assert io.sha(p)==h,p
 for p in x['pages']:assert io.sha(p['path'])==p['sha256']and p['full_frame']is True
 if not synthetic:
  g=io.guard('OP_E911_pre_view_final_v1');assert g['worker_pid']==x['creator_pid']and g['started_utc']<=x['utc']<=g['finished_utc']
 return x
