from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E936_io as io
io.permit();io.guard('OP_E936_prepare_v1');p=io.read(io.BASE+'/pre_view_audit.json');assert p['P0']=='PASS_SCOPED_PROVENANCE'and p['ready_for_registered_one_view']is True and p['all_owned_children_ended']and p['pixels']['source_RGB_bytes']==31278807 and p['pixels']['crop_RGB_bytes']==24151155
for path,h in p['bindings'].items():assert io.sha(path)==h,path
payload=io.BASE+'/pixels/crop.png';m=p['pixels']['PNG'];assert io.sha(payload)==m['SHA256']and io.local(payload).stat().st_size==m['bytes']and m['dimensions']==[2345,3433]
io.local(io.BASE+'/view').mkdir(exist_ok=False);io.write(io.BASE+'/view/intent.json',dict(utc=io.now(),tool='view_image',call_args=dict(path=str(io.local(payload)),detail='original'),payload_path=payload,PNG_SHA256=m['SHA256'],PNG_bytes=m['bytes'],dimensions=m['dimensions'],pre_view_audit_SHA256=io.sha(io.BASE+'/pre_view_audit.json'),helpers_SHA256=io.sha('data/metadata/E936_view_helpers.js.txt'),source_view_cap=1,no_retry=True,MIME_prefix_only_after_identity=True,known_primed_TRAIN_only=True));print('E936 exclusive one-view intent retained; no image displayed.')
