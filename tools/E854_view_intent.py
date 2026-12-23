from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E854_io as io
from tools.E854_verify import work
io.verify();n=int(sys.argv[1]);assert n in range(17,33);w=work(io.REG,io.BASE+'/work');assert w['ready'];folder=io.BASE+'/observations';io.local(folder).mkdir(exist_ok=True);assert not io.local(folder+'/stop.json').exists()
for prior in range(17,n):assert io.read(folder+'/'+str(prior).zfill(2)+'_observation.json')['observation']['view_status']=='COMPLETE'
assert not any(io.local(folder+'/'+str(k).zfill(2)+'_view_intent.json').exists() for k in range(n,33))
row=w['pages'][n-17];io.write(folder+'/'+str(n).zfill(2)+'_view_intent.json',dict(utc=io.now(),PDF_page=n,frame_sha256=row['sha256'],pixels=row['pixels'],full_frame_original_attempt=True,input_path='data/metadata/E854_page_'+str(n).zfill(2)+'.json'));print(str(io.local(row['path'])))
