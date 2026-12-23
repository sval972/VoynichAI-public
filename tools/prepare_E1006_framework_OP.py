from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
old=read('data/metadata/E1004_code_freeze.json');bindings={}
names=['E1004_io.py','E1004_request.py','E1004_source_controller.py','E1004_packet_A.py','E1004_packet_B.py','E1004_worker.py','E1004_driver.py','authorize_E1004_call.py','issue_E1004_launch_permit.py','prepare_E1004_reading.py','record_E1004_reading.py','qualify_E1004_gates_OP.py']
for name in names:
 p='tools/'+name;assert sha(p)==old['bindings'][p];bindings[p]=sha(p);t=(R/p).read_text().replace('E1004','E1006')
 if name=='E1004_worker.py':
  t=t.replace("p['no_retroactive_E1002_commit_identity']=False","p['document']['decoded_SHA256']='0'*64")
  t=t.replace("meta=None;digest=None","meta=None;digest=None")
  t=t.replace("p=project(c['packets']);render(p);status='COMPLETE';error=None","p=project(c['packets']);render(p);status='COMPLETE';error=None\n if p['document']is not None:\n  decoded=dest.removesuffix('.json')+'_decoded.bin';io.local(decoded).open('xb').write(p['document']['UTF8_document'].encode('utf8'))\n  if fault=='decoded_missing':io.local(decoded).unlink()\n  if fault=='decoded_mutation':io.local(decoded).write_bytes(b'owned mutation')")
 if name=='E1004_driver.py':
  t=t.replace('<=16384','<=65536').replace('>8192','>49152')
  t=t.replace("contents.append(expected)","if v['projection']['document']is not None:\n     d=io.local(v['complete_metadata_path'].replace('_metadata.json','_decoded.bin'));raw=d.read_bytes();doc=v['projection']['document']\n     if raw!=doc['UTF8_document'].encode('utf8')or len(raw)!=doc['decoded_bytes']or io.sha(d.relative_to(R))!=doc['decoded_SHA256']:raise ValueError('complete decoded bytes')\n    contents.append(expected)")
 if name=='record_E1004_reading.py':t=t.replace('<=4096','<=32768')
 ast.parse(t);(R/'tools'/name.replace('E1004','E1006')).open('x',encoding='utf8',newline='\n').write(t)
def node(t,n):return next(q for q in ast.parse(t).body if getattr(q,'name',None)==n)
for n in ['NoRedirect','acquire_one']:
 assert ast.dump(node((R/'tools/E1004_request.py').read_text(),n))==ast.dump(node((R/'tools/E1006_request.py').read_text().replace('E1006','E1004'),n))
for role in ['A','B']:
 assert ast.dump(node((R/('tools/E1004_packet_'+role+'.py')).read_text(),'packet'))==ast.dump(node((R/('tools/E1006_packet_'+role+'.py')).read_text().replace('E1006','E1004'),'packet'))
write('data/metadata/E1006_framework_preparation.json',dict(utc=now(),old_frozen_component_bindings=bindings,source_acquire_and_packet_AST_unchanged=True,changes=['namespace only for source/IO/packet/gates','worker writes complete UTF8 bytes; driver checks each byte receipt','full view and private metadata caps prospectively fixed before source'],before_actual_source=True))
print('E1006 framework prepared; unchanged qualified acquisition/packet AST verified.')
