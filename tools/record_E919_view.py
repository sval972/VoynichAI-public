from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E919_io as io
from tools.E919_claims import inventory as A
from tools.E919_claims_reference import inventory as B
path=sys.argv[1];v=io.read(path);n=v['PDF_page'];assert io.local(path).is_relative_to(R/(io.BASE+'/reading'))
folder=io.BASE+'/reading';i=io.read(folder+'/'+str(n)+'_intent.json');assert i['PDF_page']==n and io.sha(i['frame'])==i['frame_SHA256']
old=[io.read(folder+'/'+str(k)+'_return.json')['observation']for k in range(1,n)]
assert A(old+[v])==B(old+[v])
io.write(folder+'/'+str(n)+'_return.json',dict(utc=io.now(),intent_SHA256=io.sha(folder+'/'+str(n)+'_intent.json'),input_SHA256=io.sha(path),input_path=path,
 frame_SHA256=i['frame_SHA256'],observation=v,no_rerender=True))
print('E919 paired original page observation retained; later views allowed only if COMPLETE.')
