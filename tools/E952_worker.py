from pathlib import Path
import sys,os,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E952_io as io
phase,role,config,dest=sys.argv[1:];assert phase in ['window','claims']and role in ['A','B']and io.local(config).is_relative_to(R/io.BASE)and io.local(dest).is_relative_to(R/io.BASE)
c=io.read(config);inputs={config:io.sha(config)};result=None;status='SOURCE_CONTRACT_REFUSAL';error=None
try:
 if phase=='window':
  spec=c['sources'][role]['spec'];outline=c['sources'][role]['outline'];source=spec['source_path'];raw=io.local(source).read_bytes();inputs[source]=hashlib.sha256(raw).hexdigest()
  if role=='A':from tools.E952_window_A import build
  else:from tools.E952_window_B import build
  result=build(raw,spec,outline)
 else:
  frames={}
  for key in ['A','B']:
   p=c['frame_paths'][key];packet=io.read(p);inputs[p]=io.sha(p)
   if packet['phase']!='window'or packet['role']!=key or packet['status']!='COMPLETE':raise ValueError('frame packet')
   frames[key]=packet['result']
  p=c['ledger_path'];ledger=io.read(p);inputs[p]=io.sha(p)
  if ledger.get('reading_return_SHA256')!=c['reading_return_SHA256']:raise ValueError('reading provenance')
  if role=='A':from tools.E952_claims_A import check
  else:from tools.E952_claims_B import check
  result=check(ledger,frames)
 status='COMPLETE'
except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError)as e:error=type(e).__name__
for p,h in inputs.items():assert io.sha(p)==h,p
io.write(dest,dict(utc=io.now(),phase=phase,role=role,pid=os.getpid(),parent_pid=os.getppid(),status=status,result=result,error_type=error,bindings=inputs))
