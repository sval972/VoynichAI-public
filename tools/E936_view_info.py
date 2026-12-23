from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E936_io as io
io.permit();io.guard('OP_E936_authorize_view_v1');i=io.read(io.BASE+'/view/intent.json');p=io.read(io.BASE+'/pre_view_audit.json');assert i['helpers_SHA256']==io.sha('data/metadata/E936_view_helpers.js.txt')and i['pre_view_audit_SHA256']==io.sha(io.BASE+'/pre_view_audit.json')and not io.local(io.BASE+'/view/capture_receipt.json').exists()
assert i['PNG_SHA256']==io.sha(i['payload_path'])and i['PNG_SHA256']==p['pixels']['PNG']['SHA256'];print(json.dumps(dict(intent=i,intent_SHA256=io.sha(io.BASE+'/view/intent.json'),expected=dict(path=i['payload_path'],bytes=i['PNG_bytes'],SHA256=i['PNG_SHA256'],dimensions=i['dimensions']),helper_code=io.local('data/metadata/E936_view_helpers.js.txt').read_text('utf8')),separators=(',',':')))
