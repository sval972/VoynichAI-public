from pathlib import Path
import sys,json,hashlib,gzip,copy,zlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1008_io as io
from tools.E1008_input_A import load as A
from tools.E1008_input_B import load as B
from tools.E1008_owned_inputs import bind,rows
from tools.E991_ledger_io import canonical
root=io.BASE+'/qualification/frames';io.local(root).mkdir(parents=True,exist_ok=False);cases=[]
def refuse(name,change=None,records=None,decoded=None,compressed_change=None,receipt_change=None,desc_change=None,counts_change=None):
 ds,counts=bind(root+'/'+name,records)
 if counts_change:counts_change(counts)
 for role,d in ds.items():
  if decoded is not None:
   data=gzip.compress(decoded,mtime=0);io.local(d['path']).write_bytes(data);r=io.read(d['receipt']);r.update(rows=decoded.count(b'\n'),decoded_bytes=len(decoded),decoded_SHA256=hashlib.sha256(decoded).hexdigest(),compressed_bytes=len(data),compressed_SHA256=hashlib.sha256(data).hexdigest());io.local(d['receipt']).write_text(json.dumps(r));d.update(path_SHA256=io.sha(d['path']),receipt_SHA256=io.sha(d['receipt']))
  if change:
   rs=rows();change(rs);plain=b''.join(canonical(x)for x in rs);data=gzip.compress(plain,mtime=0);io.local(d['path']).write_bytes(data);r=io.read(d['receipt']);r.update(rows=len(rs),decoded_bytes=len(plain),decoded_SHA256=hashlib.sha256(plain).hexdigest(),compressed_bytes=len(data),compressed_SHA256=hashlib.sha256(data).hexdigest());io.local(d['receipt']).write_text(json.dumps(r));d.update(path_SHA256=io.sha(d['path']),receipt_SHA256=io.sha(d['receipt']))
  if compressed_change:
   data=compressed_change(io.local(d['path']).read_bytes());io.local(d['path']).write_bytes(data);r=io.read(d['receipt']);r.update(compressed_bytes=len(data),compressed_SHA256=hashlib.sha256(data).hexdigest());io.local(d['receipt']).write_text(json.dumps(r));d.update(path_SHA256=io.sha(d['path']),receipt_SHA256=io.sha(d['receipt']))
  if receipt_change:
   r=io.read(d['receipt']);receipt_change(r);io.local(d['receipt']).write_text(json.dumps(r));d['receipt_SHA256']=io.sha(d['receipt'])
  if desc_change:desc_change(d)
  f=A if role=='A'else B
  try:f(d,counts)
  except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError,OSError,EOFError,zlib.error):pass
  else:raise AssertionError((name,role))
 cases.append(name)
for name,change in [('slotbool',lambda r:r[0].update(slot=False)),('index_gap',lambda r:r[0]['member'].update(index=1)),('indexbool',lambda r:r[0]['member'].update(index=False)),('raw_name_hash',lambda r:r[0]['member'].update(original_name_SHA256='0'*64)),('raw_name_hex',lambda r:r[0]['member'].update(original_name_hex='00')),('safe_inconsistent',lambda r:r[0]['member'].update(safe_relative_path=False)),('method_inconsistent',lambda r:r[0]['member'].update(compression_supported=False)),('modebool',lambda r:r[0]['member'].update(UNIX_file_type_bits=True)),('extra_type_bool',lambda r:r[0]['member'].update(extra_types=[True])),('extra_key',lambda r:r[0]['member'].update(unknown=1))]:refuse(name,change=change)
for name,decoded in [('duplicateJSON',b'{"slot":0,"slot":1}\n'),('NaN',b'NaN\n'),('overflow',b'1e9999\n'),('surrogate',b'"\\ud800"\n'),('invalidUTF8',b'"\xff"\n'),('trailingJSON',b'{}{}\n'),('no_final_LF',canonical(rows()[0])[:-1])]:refuse(name,decoded=decoded)
refuse('CRC',compressed_change=lambda b:b[:-8]+bytes([b[-8]^1])+b[-7:]);refuse('EOF',compressed_change=lambda b:b[:-1]);refuse('junk_tail',compressed_change=lambda b:b+b'junk')
for name,change in [('receipt_rowbool',lambda r:r.update(rows=True)),('receipt_logical_overcap',lambda r:r.update(decoded_bytes=128*2**20+1)),('receipt_rows_overcap',lambda r:r.update(rows=131069)),('receipt_wrong_decoded_hash',lambda r:r.update(decoded_SHA256='0'*64)),('receipt_partial',lambda r:r.update(status='PARTIAL'))]:refuse(name,receipt_change=change)
refuse('descriptor_hash',desc_change=lambda d:d.update(path_SHA256='0'*64));refuse('countbool',counts_change=lambda c:c.__setitem__(0,True));refuse('expected_missing',counts_change=lambda c:c.__setitem__(0,0))
paths=['tools/E1008_input_A.py','tools/E1008_input_B.py','tools/E1008_owned_inputs.py','tools/qualify_E1008_frames_OP.py']
io.write(io.BASE+'/frames_qualification.json',dict(utc=io.now(),status='PASS',refusals=cases,no_actual_cached_source_decodes=True,bindings={p:io.sha(p)for p in paths}));print('E1008 strict full frame/metadata/CRC/EOF/cap refusal checks PASS',len(cases))
