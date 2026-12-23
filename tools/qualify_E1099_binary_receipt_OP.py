from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1099_io as io
from tools.E1099_lifecycle import exact_return
assert io.verify(io.OWNED);root=io.BASE+'/qualification/binary_window_v2';i=io.read(root+'/intent.json');raw=io.local(i['path']).read_bytes();r=io.read(root+'/original_tool_return.json')
assert len(raw)==i['bytes'] and io.sha(i['path'])==i['SHA256'] and exact_return(r,raw);checks=1
for key,value in [('exit_code',True),('exit_code',1),('session_id',1),('output',r['output'][:-1]),('output',r['output'].replace('\n','\r\n')),('output',True)]:
    bad=copy.deepcopy(r);bad[key]=value
    try:exact_return(bad,raw);accepted=True
    except Exception:accepted=False
    assert not accepted;checks+=1
paths=['tools/show_E1099_binary_window_OP.py','tools/console_ascii_bytes_v1.py','tools/E1099_lifecycle.py','tools/E1099_io.py',io.OWNED,root+'/intent.json',root+'/common_ascii.txt',root+'/original_tool_return.json','tools/qualify_E1099_binary_receipt_OP.py']
io.write('data/metadata/E1099_binary_wrapper_qualification_v2.json',dict(utc=io.now(),status='PASS_ACTUAL_OWNED_BINARY_WRAPPER',checks=checks,source_calls=0,actual_controller_context=True,same_production_fixed_wrapper_and_helper=True,bindings={p:io.sha(p) for p in paths}))
print('E1099 actual owned binary-wrapper whole-byte receipt and refusal controls PASS; no source call.')
