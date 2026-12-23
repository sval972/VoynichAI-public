from tools import E890_io as io
from tools.E885_preflight import canonical
def check():
 p=canonical(io.BASE+'/run');c=canonical('cache/E890')
 if p.exists() or c.exists() or not p.parent.is_dir() or not c.parent.is_dir():raise ValueError('PARENTS_OR_EXCLUSIVE_SCOPES_NOT_READY')
 for suffix in ['reading','launch_permit.json','independent_audit.json']:
  if io.local(io.BASE+'/'+suffix).exists():raise ValueError('EXCLUSIVE_ACTUAL_ARTIFACT_EXISTS')
 io.preserve();return dict(run_parent_ready=True,cache_parent_ready=True,actual_run_cache_reading_permit_final_absent=True,old_missing_originals_preserved=True)
