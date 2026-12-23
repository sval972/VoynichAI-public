from pathlib import Path
import sys,os,json,time,zipfile,zlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1010_io as io
from tools.E991_ledger_io import Writer,canonical
from tools.E1010_view import render
role,config,dest=sys.argv[1:];assert role in ['A','B'];c=io.read(config);owned=io.local(config).is_relative_to(io.local(io.BASE+'/qualification'));fault=c.get('faults',{}).get(role)if owned else None
assert io.local(dest).is_relative_to(io.local(io.BASE))
if not owned:io.verify_inputs();assert config==io.BASE+'/actual_config.json'and set(c)=={'problem'}
if fault=='failure':sys.exit(3)
if fault=='missing':sys.exit(0)
if fault=='deadline':time.sleep(5)
p=None;ledger=None;meta=None;digest=None;files=None;doc_file=None;stem=dest.removesuffix('.json');assets=stem+'_assets'
try:
 if role=='A':
  from tools.E1010_integrity_A import project
 else:
  from tools.E1010_integrity_B import project
 p,records,files,doc=project(c['problem'],assets,owned);render(p);path=stem+'_members.jsonl.gz';writer=Writer(io.local(path),1 if fault=='ledger_cap'else 65536);complete=False
 try:
  for row in records:writer.add(row)
  complete=True
 finally:
  receipt=writer.receipt();rp=stem+('_receipt.json'if complete else'_prefix_receipt.json');io.write(rp,receipt if complete else dict(logical_scope_complete=False,retained_complete_row_prefix=receipt))
 ledger=dict(path=path,receipt=rp);dp=stem+'_document.json';io.local(dp).open('xb').write(canonical(doc));doc_file=dict(path=dp,bytes=io.local(dp).stat().st_size,SHA256=io.sha(dp))
 if fault=='disagreement':p['pixel_decodes']=1
 meta=stem+'_metadata.json';io.local(meta).open('xb').write(canonical(p));digest=io.sha(meta)
 if fault=='metadata_missing':io.local(meta).unlink()
 if fault=='metadata_mutation':io.local(meta).write_bytes(b'owned mutation')
 if fault=='ledger_missing':io.local(path).unlink()
 if fault=='ledger_mutation':
  with io.local(path).open('ab')as f:f.write(b'owned mutation')
 if fault=='receipt_missing':io.local(rp).unlink()
 if fault=='receipt_mutation':io.local(rp).write_bytes(b'{}')
 if fault=='file_missing':io.local(files[0]['path']).unlink()
 if fault=='file_mutation':io.local(files[0]['path']).write_bytes(b'owned mutation')
 if fault=='document_missing':io.local(dp).unlink()
 if fault=='document_mutation':io.local(dp).write_bytes(b'owned mutation')
 status='COMPLETE';error=None
except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError,OSError,EOFError,zipfile.BadZipFile,zlib.error,NotImplementedError)as e:
 p=None;status='CONTRACT_REFUSAL';error='FIXED_MEMBER_SCOPE_HEADER_DECODER_MANIFEST_FILE_FORMAT_OR_VIEW_REFUSAL';io.write(stem+'_private_error.json',dict(type=type(e).__name__,message=str(e),source_material_private_not_a_human_reading=True))
io.write(dest,dict(utc=io.now(),role=role,pid=os.getpid(),parent_pid=os.getppid(),status=status,projection=p,ledger=ledger,complete_metadata_path=meta,complete_metadata_SHA256=digest,member_files=files,document_file=doc_file,assets=assets,error_type=error));print('E1010 actor ended; all available exact bytes/receipts private, no member names or contents displayed.')
