from pathlib import Path
import sys,os,time,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1005_io as io
from tools.E991_ledger_io import Writer
from tools.E1005_view import render
def main():
 role,config,dest=sys.argv[1:];assert role in ['A','B'];c=io.read(config);owned=io.local(config).is_relative_to(io.local(io.BASE+'/qualification'));assert io.local(dest).is_relative_to(io.local(io.BASE));fault=c.get('faults',{}).get(role)if owned else None
 if not owned:
  io.verify_source();assert config==io.BASE+'/actual_config.json'and set(c)=={'packets'}and c['packets']==[io.BASE+'/raw/0/packet.json']
 if fault=='failure':sys.exit(3)
 if fault=='missing':sys.exit(0)
 if fault=='deadline':time.sleep(5)
 p=None;ledgers={};root=None;metadata=None;metadata_sha=None;stem=dest.removesuffix('.json')
 def ledger(name,rows):
  path=stem+'_'+name+'.jsonl.gz';writer=Writer(io.local(path),1 if fault=='ledger_cap'else 4*2**20);complete=False
  try:
   for row in rows:writer.add(row)
   complete=True
  finally:
   receipt=writer.receipt();rp=stem+'_'+name+('_receipt.json'if complete else'_prefix_receipt.json');io.write(rp,receipt if complete else dict(logical_scope_complete=False,retained_complete_row_prefix=receipt))
  return dict(path=path,receipt=rp)
 try:
  if role=='A':
   from tools.E1005_metadata_A import project
  else:
   from tools.E1005_metadata_B import project
  p,nodes,certificates,payload=project(c['packets'],c.get('owned_expected_tree')if owned else None);render(p)
  ledgers['nodes']=ledger('nodes',nodes);ledgers['certificates']=ledger('certificates',certificates)
  if payload is not None:
   path=stem+'_root_tree_payload.bin';io.local(path).open('xb').write(payload);root=dict(path=path,bytes=len(payload),SHA256=io.sha(path))
  if fault=='disagreement':p['UTF8_and_Git_mode_interpretation_conditional']=False
  metadata=stem+'_metadata.json';io.local(metadata).open('xb').write((json.dumps(p,ensure_ascii=True,sort_keys=True,separators=(',',':'))+'\n').encode('ascii'));metadata_sha=io.sha(metadata)
  if fault=='metadata_missing':io.local(metadata).unlink()
  if fault=='metadata_mutation':
   with io.local(metadata).open('ab')as f:f.write(b'owned mutation')
  if fault=='ledger_missing':io.local(ledgers['certificates']['path']).unlink()
  if fault=='ledger_mutation':
   with io.local(ledgers['nodes']['path']).open('ab')as f:f.write(b'owned mutation')
  if fault=='root_mutation'and root is not None:
   with io.local(root['path']).open('ab')as f:f.write(b'owned mutation')
  status='COMPLETE';error=None
 except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError,OSError,EOFError):p=None;status='CONTRACT_REFUSAL';error='FIXED_TREE_FRAME_HASH_LEDGER_OR_VIEW_REFUSAL'
 io.write(dest,dict(utc=io.now(),role=role,pid=os.getpid(),parent_pid=os.getppid(),status=status,projection=p,ledgers=ledgers,root_payload=root,complete_metadata_path=metadata,complete_metadata_SHA256=metadata_sha,error_type=error));print('E1005 tree actor ended; complete ledgers/certificates or explicit unknown, no source listing or payload display.')
if __name__=='__main__':main()
