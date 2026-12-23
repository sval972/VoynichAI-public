from pathlib import Path
import sys,hashlib,base64
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1089_io as io
I=io.read('data/metadata/E1089_owned_inputs.json');v={}
for key,name in [('small','synthetic_PNG'),('large','large_PNG')]:
    row=I[name];raw=io.owned(row['path']).read_bytes();encoded=base64.b64encode(raw).decode('ascii');v[key]={k:row[k]for k in ['path','bytes','SHA256','dimensions']};v[key].update(call_path=str(io.local(row['path'])),encoded_ASCII_SHA256=hashlib.sha256(encoded.encode('ascii')).hexdigest())
    if key=='small':v['small_base64']=encoded
io.write(io.BASE+'/qualification/V8_owned_vectors.json',v);print('E1089 owned small/2MiB recipe and independent byte/encoded SHA oracles saved; no source.')
