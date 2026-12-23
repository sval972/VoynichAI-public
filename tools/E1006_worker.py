from pathlib import Path
import sys,os,time,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1006_io as io
from tools.E1006_view import render
role,config,dest=sys.argv[1:];assert role in ['A','B'];c=io.read(config);owned=io.local(config).is_relative_to(io.local(io.BASE+'/qualification'));assert io.local(dest).is_relative_to(io.local(io.BASE));fault=c.get('faults',{}).get(role)if owned else None
if not owned:
 io.verify_source();assert config==io.BASE+'/actual_config.json'and set(c)=={'packets'}and c['packets']==[io.BASE+'/raw/'+str(i)+'/packet.json'for i in range(1)]
if fault=='failure':sys.exit(3)
if fault=='missing':sys.exit(0)
if fault=='deadline':time.sleep(5)
p=None;meta=None;digest=None
try:
 if role=='A':
  from tools.E1006_metadata_A import project
 else:
  from tools.E1006_metadata_B import project
 p=project(c['packets']);render(p);status='COMPLETE';error=None
 if p['document']is not None:
  decoded=dest.removesuffix('.json')+'_decoded.bin';io.local(decoded).open('xb').write(p['document']['UTF8_document'].encode('utf8'))
  if fault=='decoded_missing':io.local(decoded).unlink()
  if fault=='decoded_mutation':io.local(decoded).write_bytes(b'owned mutation')
 if fault=='disagreement':p['document']['decoded_SHA256']='0'*64
 meta=dest.removesuffix('.json')+'_metadata.json';io.local(meta).open('xb').write((json.dumps(p,ensure_ascii=True,sort_keys=True,separators=(',',':'))+'\n').encode('ascii'));digest=io.sha(meta)
 if fault=='metadata_missing':io.local(meta).unlink()
 if fault=='metadata_mutation':
  with io.local(meta).open('ab')as f:f.write(b'owned mutation')
except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError,OSError,EOFError):p=None;status='CONTRACT_REFUSAL';error='FIXED_METADATA_PACKET_HEADER_JSON_OR_VIEW_REFUSAL'
io.write(dest,dict(utc=io.now(),role=role,pid=os.getpid(),parent_pid=os.getppid(),status=status,projection=p,complete_metadata_path=meta,complete_metadata_SHA256=digest,error_type=error));print('E1006 metadata actor ended; no descriptions, private errors, source payload or native data displayed.')
