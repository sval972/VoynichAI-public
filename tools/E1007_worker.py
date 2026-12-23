from pathlib import Path
import sys,os,time,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1007_io as io
from tools.E991_ledger_io import Writer
from tools.E1007_view import render
role,config,dest=sys.argv[1:];assert role in ['A','B'];c=io.read(config);owned=io.local(config).is_relative_to(io.local(io.BASE+'/qualification'));fault=c.get('faults',{}).get(role)if owned else None
assert io.local(dest).is_relative_to(io.local(io.BASE))
if not owned:io.verify_source();assert config==io.BASE+'/actual_config.json'and set(c)=={'packets'}and c['packets']==[io.BASE+'/raw/'+str(i)+'/packet.json'for i in range(2)]
if fault=='failure':sys.exit(3)
if fault=='missing':sys.exit(0)
if fault=='deadline':time.sleep(5)
p=None;meta=None;digest=None;ledger=None;stem=dest.removesuffix('.json')
try:
 if role=='A':
  from tools.E1007_metadata_A import project
 else:
  from tools.E1007_metadata_B import project
 p,rows=project(c['packets'],c.get('owned_pins')if owned else None);render(p);lp=stem+'_members.jsonl.gz';writer=Writer(io.local(lp),1 if fault=='ledger_cap'else 128*2**20);complete=False
 try:
  for row in rows:writer.add(row)
  complete=True
 finally:
  receipt=writer.receipt();rp=stem+('_receipt.json'if complete else'_prefix_receipt.json');io.write(rp,receipt if complete else dict(logical_scope_complete=False,retained_complete_row_prefix=receipt))
 ledger=dict(path=lp,receipt=rp)
 if fault=='disagreement':p['no_member_roles_or_native_admission']=False
 meta=stem+'_metadata.json';io.local(meta).open('xb').write((json.dumps(p,sort_keys=True,separators=(',',':'),ensure_ascii=True)+'\n').encode('ascii'));digest=io.sha(meta)
 if fault=='metadata_missing':io.local(meta).unlink()
 if fault=='metadata_mutation':io.local(meta).write_bytes(b'owned mutation')
 if fault=='ledger_missing':io.local(lp).unlink()
 if fault=='ledger_mutation':
  with io.local(lp).open('ab')as handle:handle.write(b'owned mutation')
 if fault=='receipt_missing':io.local(rp).unlink()
 if fault=='receipt_mutation':io.local(rp).write_bytes(b'{}')
 status='COMPLETE';error=None
except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError,OSError,EOFError):p=None;status='CONTRACT_REFUSAL';error='FIXED_ARCHIVE_FRAME_IDENTITY_DIRECTORY_LEDGER_OR_VIEW_REFUSAL'
io.write(dest,dict(utc=io.now(),role=role,pid=os.getpid(),parent_pid=os.getppid(),status=status,projection=p,ledger=ledger,complete_metadata_path=meta,complete_metadata_SHA256=digest,error_type=error));print('E1007 actor ended; full directory metadata or explicit unknown, zero member payload opens.')
