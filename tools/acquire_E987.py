from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E987_io as io
io.permit();io.guard('OP_E987_authorize_call_v1');s=io.read(io.SOURCE);assert io.read(io.BASE+'/tool_intent.json')['urls']==[v['url']for v in s['sources']]
t=io.owned([io.WORKER,'-I','-S','-B','-X','utf8','tools/E987_request.py'],io.BASE+'/source_controller',45);io.write(io.BASE+'/source_controller_terminal.json',t)
assert t['returncode']==0 and t['child_ended']and not t['timeout']
from tools.E987_source_bindings import snapshot
b=snapshot(s)
for index,pin in enumerate(s['sources']):
 p=io.read(s['private_root']+'/'+str(index)+'/packet.json');assert p['creator_pid']==t['child_pid']and p['parent_pid']==t['parent_pid']and p['url']==pin['url']and p['logical_open_calls']in [0,1]
io.write(io.BASE+'/source_receipt.json',dict(utc=io.now(),local_source_bindings=b,all_owned_children_ended=True,body_not_displayed_or_redistributed=True))
print('E987 source child ended; bounded private packets hash-bound, no content interpreted.')
