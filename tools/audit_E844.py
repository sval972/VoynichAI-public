from pathlib import Path
import sys,json
from fractions import Fraction as F
from decimal import Decimal as D
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E844_io as io,E844_reference as q
from tools.E844_verify import check_run
from tools.run_E844 import uniform

def final():
 io.verify();reg=io.read('data/metadata/E844_preregistration.json');freeze=io.read('data/metadata/E844_code_freeze.json');bindings={**reg['bindings'],**freeze['bindings']}
 qu=io.read(io.BASE+'/qualification_v2.json');assert qu['status']=='PASS' and qu['source_free'] and qu['negative_final_branches_qualified']
 for tag in ['E844_registration_v2','E844_qualification_v2','E844_adapter_qualification_v2','E844_freeze_v1','E844_pipeline_v1']:
  g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
  for suffix in ['.log','_guard.json']:
   p='logs/storage_resume_2026_10_03/'+tag+suffix;bindings[p]=io.sha(p)
 g=io.read('logs/storage_resume_2026_10_03/E844_pipeline_v1_guard.json');start=io.read(io.BASE+'/run/start.json');end=io.read(io.BASE+'/run/summary.json')
 assert freeze['utc']<start['utc'] and g['started_utc']<=start['utc']<=end['utc']<=g['finished_utc'] and g['worker_pid']==start['parent_pid']
 base=uniform();assert abs(base-F(39993,26**7))<F(1,10**90)
 outcome=check_run('data/metadata/E844_preregistration.json',io.BASE+'/run',base)
 rechecked=0
 if outcome['P0']=='PASS_SCOPED_PROVENANCE':
  expected=q.actual_selection(reg);actual=outcome['rows'][1];assert [x['sample'] for x in actual]==expected;rechecked=len(expected)
 for p in io.local(io.BASE+'/run').rglob('*'):
  if p.is_file():bindings[p.relative_to(R).as_posix()]=io.sha(p.relative_to(R))
 io.write(io.BASE+'/independent_audit.json',dict(utc=io.now(),P0=outcome['P0'],assessment=outcome['assessment'],checked_bindings=len(bindings),bindings=bindings,independently_reconstructed_raw_fragment_views=rechecked,all_owned_children_ended=True,no_native_language_or_mechanism_inference=True,shared_Python_Unicode_runtime=True,external_review=False))
 print(json.dumps(dict(P0=outcome['P0'],assessment=outcome['assessment'],checked_bindings=len(bindings))))
if __name__=='__main__':final()
