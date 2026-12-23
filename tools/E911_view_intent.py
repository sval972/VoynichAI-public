from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E911_io as io
from tools.E911_gate import check
n=int(sys.argv[1]);assert n in range(25,33)
x=check(io.BASE+'/independent_pre_view_audit.json');folder=io.BASE+'/observations';io.local(folder).mkdir(exist_ok=True)
assert not io.local(folder+'/stop.json').exists()
for prior in range(25,n):
 assert io.read(folder+'/'+str(prior).zfill(2)+'_observation.json')['observation']['view_status']=='COMPLETE'
 assert io.read(folder+'/'+str(prior).zfill(2)+'_view_intent.json')['pre_view_snapshot_sha256']==io.sha(io.BASE+'/independent_pre_view_audit.json')
assert not any(io.local(folder+'/'+str(k).zfill(2)+'_view_intent.json').exists()for k in range(n,33))
row=x['pages'][n-25];assert row['PDF_page']==n
io.write(folder+'/'+str(n).zfill(2)+'_view_intent.json',dict(utc=io.now(),PDF_page=n,
 frame_sha256=row['sha256'],pixels=row['pixels'],full_frame_original_attempt=True,
 pre_view_snapshot_sha256=io.sha(io.BASE+'/independent_pre_view_audit.json'),
 input_path='data/metadata/E911_page_'+str(n).zfill(2)+'.json'))
print(str(io.local(row['path'])))
