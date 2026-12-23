from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E919_io as io
io.permit();io.guard('OP_E919_pre_view_v1');n=int(sys.argv[1]);assert n in [1,2,3,4]
a=io.read(io.BASE+'/independent_pre_view_audit.json');assert a['ready']
for p,h in a['bindings'].items():assert io.sha(p)==h,p
folder=io.BASE+'/reading';io.local(folder).mkdir(exist_ok=True)
for k in range(1,n):assert io.read(folder+'/'+str(k)+'_return.json')['observation']['view_status']=='COMPLETE'
assert not any(io.local(folder+'/'+str(k)+'_intent.json').exists()for k in range(n,5))
row=a['pages'][n-1];assert row['PDF_page']==n
io.write(folder+'/'+str(n)+'_intent.json',dict(utc=io.now(),PDF_page=n,frame=row['path'],frame_SHA256=row['sha256'],pixels=row['pixels'],
 pre_view_SHA256=io.sha(io.BASE+'/independent_pre_view_audit.json'),full_frame_original_once=True))
print('E919 exclusive original page intent retained.')
