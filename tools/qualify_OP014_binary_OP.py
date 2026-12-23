from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import OP014_io as io
from tools.OP014_lifecycle import exact
assert io.verify(io.OWNED);root=io.BASE+'/owned_binary';i=io.read(root+'/intent.json');raw=io.local(i['path']).read_bytes();r=io.read(root+'/original_tool_return.json');assert len(raw)==i['bytes'] and io.sha(i['path'])==i['SHA256'] and exact(r,raw);checks=1
for k,v in [('exit_code',True),('exit_code',1),('session_id',1),('output',r['output'][:-1]),('output',r['output'].replace('\n','\r\n')),('output',True)]:
    z=copy.deepcopy(r);z[k]=v
    try:exact(z,raw);ok=True
    except Exception:ok=False
    assert not ok;checks+=1
paths=['tools/show_OP014_binary_window_OP.py','tools/console_ascii_bytes_v1.py','tools/qualify_OP014_binary_OP.py','tools/OP014_lifecycle.py',io.OWNED,root+'/intent.json',root+'/common_ascii.txt',root+'/original_tool_return.json'];io.write('data/metadata/OP014_binary_qualification_v1.json',dict(utc=io.now(),status='PASS',checks=checks,source_views=0,actual_reviewers=0,bindings={p:io.sha(p) for p in paths}));print('OP014 actual binary readiness wrapper/changed-return refusal PASS7; source/humans0.')
