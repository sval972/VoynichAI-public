from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E936_io as io
io.guard('OP_E936_transport_qualification_v1');v=io.read(io.BASE+'/qualification/vectors.json');assert v['helpers_SHA256']==io.sha('data/metadata/E936_view_helpers.js.txt')and v['raw_owned_return_SHA256']==io.sha(v['raw_owned_return'])and not io.local(io.BASE+'/V8_owned_return_qualification.json').exists()
print(json.dumps(dict(vectors=v['vectors'],fixture=v['fixture'],owned_return=io.read(v['raw_owned_return'])['return_value'],owned_return_SHA256=v['raw_owned_return_SHA256'],helper_code=io.local('data/metadata/E936_view_helpers.js.txt').read_text('utf8'),helper_SHA256=v['helpers_SHA256']),separators=(',',':')))
