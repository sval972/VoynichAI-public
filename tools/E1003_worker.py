from pathlib import Path
import sys,os,time,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1003_io as io
from tools.E1003_view import render
role,config,dest=sys.argv[1:];assert role in ['A','B'];c=io.read(config);owned=io.local(config).is_relative_to(io.local(io.BASE+'/qualification'));assert io.local(dest).is_relative_to(io.local(io.BASE));fault=c.get('faults',{}).get(role)if owned else None
if not owned:
 io.verify_source();assert config==io.BASE+'/actual_config.json'and set(c)=={'packets'}and c['packets']==[io.BASE+'/raw/'+str(i)+'/packet.json'for i in range(2)]
if fault=='failure':sys.exit(3)
if fault=='missing':sys.exit(0)
if fault=='deadline':time.sleep(5)
p=None;meta=None;digest=None
try:
 if role=='A':
  from tools.E1003_metadata_A import project
 else:
  from tools.E1003_metadata_B import project
 p=project(c['packets']);render(p);status='COMPLETE';error=None
 if fault=='disagreement':p['no_retroactive_E1002_commit_identity']=False
 meta=dest.removesuffix('.json')+'_metadata.json';io.local(meta).open('xb').write((json.dumps(p,ensure_ascii=True,sort_keys=True,separators=(',',':'))+'\n').encode('ascii'));digest=io.sha(meta)
 if fault=='metadata_missing':io.local(meta).unlink()
 if fault=='metadata_mutation':
  with io.local(meta).open('ab')as f:f.write(b'owned mutation')
except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError,OSError,EOFError):p=None;status='CONTRACT_REFUSAL';error='FIXED_METADATA_PACKET_HEADER_JSON_OR_VIEW_REFUSAL'
io.write(dest,dict(utc=io.now(),role=role,pid=os.getpid(),parent_pid=os.getppid(),status=status,projection=p,complete_metadata_path=meta,complete_metadata_SHA256=digest,error_type=error));print('E1003 metadata actor ended; no descriptions, private errors, source payload or native data displayed.')
