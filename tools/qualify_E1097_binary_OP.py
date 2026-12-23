from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1097_io as io
from tools.E1097_lifecycle import exact
assert io.verify(io.OWNED);root=io.BASE+'/binary_owned';i=io.read(root+'/intent.json');r=io.read(root+'/original_tool_return.json');raw=io.local(i['path']).read_bytes();assert len(raw)==i['bytes'] and io.sha(i['path'])==i['SHA256'] and exact(r,raw);checks=1
for key,val in [('exit_code',True),('exit_code',1),('session_id',1),('output',r['output'][:-1]),('output',r['output'].replace('\n','\r\n')),('output',True)]:
    z=copy.deepcopy(r);z[key]=val
    try:exact(z,raw);ok=True
    except Exception:ok=False
    assert not ok;checks+=1
paths=['tools/show_E1097_binary_window_OP.py','tools/console_ascii_bytes_v1.py','tools/E1097_lifecycle.py','tools/qualify_E1097_binary_OP.py',io.OWNED,root+'/intent.json',root+'/common_ascii.txt',root+'/original_tool_return.json'];io.write('data/metadata/E1097_binary_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,actual_fixed_wrapper_whole_receipt=True,bindings={p:io.sha(p) for p in paths}));print('E1097 actual binary window/changed returns qualification PASS7; source0.')
