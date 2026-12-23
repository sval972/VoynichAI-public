from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1002_io as io
from tools.E1002_assessment import assess
io.permit();io.guard('OP_E1002_reading_return_v1');a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended']and io.read(io.BASE+'/reading/return.json')['status']=='COMPLETE'
for p,h in a['bindings'].items():assert io.sha(p)==h,p
path=io.BASE+'/manual_assessment.json';assessment=io.read(path);r=assess(a['projection'],assessment);io.write(io.BASE+'/documentary_final.json',dict(utc=io.now(),P0=a['P0'],**r,bindings={p:io.sha(p)for p in [path,io.BASE+'/independent_audit.json',io.BASE+'/reading/return.json']},window_UTF8_SHA256=None if a['projection']is None else a['projection']['window_UTF8_SHA256'],no_source_tail_or_data_or_H012_admission=True));print('E1002 one-observer documentary source assertions recorded; not independent semantic or physical truth.')
