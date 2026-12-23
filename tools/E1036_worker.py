from pathlib import Path
import sys,os,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1036_io as io
from tools.E1036_packet import load
def summarize(p,metadata,selection):
 return dict(source_status=p['source_status'],reported_status=p['response_status'],header_gate=p['header_gate'],body_complete=p['body_complete'],entity_retained_bytes=p['entity_retained_bytes'],entity_SHA256=p['entity_SHA256'],directory_member_count=None if metadata is None else metadata['directory_member_count'],reported_total_uncompressed_bytes=None if metadata is None else metadata['advertised_total_uncompressed_bytes'],directory_records=None if selection is None else selection['directory_records'],file_records=None if selection is None else selection['file_records'],expected_name_conditions=None if selection is None else selection['conditions'],primary=None if selection is None else selection['primary'],member_payload_decompressions=0,member_payload_permission='DEFAULT_CLOSED',CRC_and_actual_payload_integrity_NOT_VERIFIED=True,no_physical_or_native_admission=True)
def run(role,config,dest,owned=False):
 c=io.read(config)
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification')) and io.local(dest).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.source();assert c==dict(source=io.SOURCE) and config==io.BASE+'/actual_config.json' and dest==io.BASE+'/run/'+role+'.json'
 fault=c.get('faults',{}).get(role)
 if fault=='failure':return 17
 if fault=='missing':return 0
 if fault=='deadline':time.sleep(2)
 from importlib import import_module
 measure=import_module('tools.E1036_directory_'+role).measure;path=dest[:-5]+'_ledger.jsonl';status='COMPLETE';projection=None;private_error=None;source_bindings={p.relative_to(R).as_posix():io.sha(p.relative_to(R))for p in io.local(c['source']).parent.iterdir()if p.is_file()}
 try:
  p=load(c['source']);metadata=selection=None
  if p['source_status']=='COMPLETE_BODY':
   try:metadata,selection=measure(io.local(c['source']).with_name('retained_entity.bin').read_bytes())
   except (AssertionError,ValueError,UnicodeError,TypeError,RecursionError,OverflowError)as e:metadata=selection=None;private_error=type(e).__name__
  projection=summarize(p,metadata,selection);raw=io.canonical(dict(metadata=metadata,selection=selection,projection=projection));assert len(raw)<=8*2**20
  if fault=='disagreement':projection=dict(projection,primary='owned_fault')
  io.local(path).open('xb').write(raw)
 except (AssertionError,OSError,ValueError,KeyError,TypeError,UnicodeError,OverflowError)as e:status='CONTRACT_REFUSAL';private_error=type(e).__name__
 if not io.local(path).exists():io.local(path).open('xb').write(io.canonical(dict(contract_refusal=True)))
 io.write(dest,dict(utc=io.now(),role=role,pid=os.getpid(),parent_pid=os.getppid(),status=status,projection=projection,ledger=dict(path=path,bytes=io.local(path).stat().st_size,SHA256=io.sha(path)),source_bindings=source_bindings,private_error=private_error));return 0
if __name__=='__main__':sys.exit(run(sys.argv[1],sys.argv[2],sys.argv[3],len(sys.argv)==5 and sys.argv[4]=='OWNED'))
