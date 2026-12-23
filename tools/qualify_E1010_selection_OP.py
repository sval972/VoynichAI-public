from pathlib import Path
import sys,copy,json,gzip,hashlib,zlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1010_io as io
from tools.E1010_selection_A import load as A
from tools.E1010_selection_B import load as B
from tools.E1010_owned_inputs import bind
from tools.E991_ledger_io import canonical
root=io.BASE+'/qualification/selection';io.local(root).mkdir(parents=True,exist_ok=False);p=bind(root+'/positive');a=A(p['inputs']['A'],p['selection_logical_SHA256']);b=B(p['inputs']['B'],p['selection_logical_SHA256']);assert a==b and len(a)==8;bad=[]
def refuse(name,edit=None,plain=None,compression=None,receipt=None):
 p=bind(root+'/'+name)
 for role,d in p['inputs'].items():
  rows=copy.deepcopy(a)
  if edit:edit(rows)
  decoded=b''.join(canonical(r)for r in rows)if plain is None else plain;data=gzip.compress(decoded,mtime=0)
  if compression:data=compression(data)
  io.local(d['path']).write_bytes(data);r=dict(status='COMPLETE',rows=len(rows),decoded_bytes=len(decoded),decoded_SHA256=hashlib.sha256(decoded).hexdigest(),compressed_bytes=len(data),compressed_SHA256=hashlib.sha256(data).hexdigest())
  if receipt:receipt(r)
  io.local(d['receipt']).write_text(json.dumps(r)+'\n');d.update(path_SHA256=io.sha(d['path']),receipt_SHA256=io.sha(d['receipt']));f=A if role=='A'else B
  try:f(d,hashlib.sha256(decoded).hexdigest())
  except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,OSError,EOFError,zlib.error):pass
  else:raise AssertionError((name,role))
 bad.append(name)
for name,edit in [('ordinal_bool',lambda r:r[0].update(ordinal=False)),('ordinal_gap',lambda r:r[0].update(ordinal=1)),('role',lambda r:r[0].update(role='TRAIN')),('open_permission',lambda r:r[0].update(payload_read_permission='OPEN')),('writer_claim',lambda r:r[0].update(no_writer_identity_inferred=False)),('alphabet',lambda r:r[0].update(key=['Other','character00','sample00'])),('unsafe',lambda r:r[0].update(key=['Latin','..','sample00'])),('indexbool',lambda r:r[0].update(image_index=True)),('indexreuse',lambda r:r[1].update(image_index=0)),('keyorder',lambda r:r[0].update(key=['Latin','ZZZ','sample00'])),('extra',lambda r:r[0].update(extra=1)),('missing_row',lambda r:r.pop())]:refuse(name,edit)
refuse('CRC',compression=lambda b:b[:-8]+bytes([b[-8]^1])+b[-7:]);refuse('EOF',compression=lambda b:b[:-1]);refuse('receiptbool',receipt=lambda r:r.update(rows=True));refuse('logical_cap',receipt=lambda r:r.update(decoded_bytes=16385));refuse('duplicateJSON',plain=b'{"ordinal":0,"ordinal":1}\n');refuse('nonfinite',plain=b'1e9999\n');refuse('surrogate',plain=b'"\\ud800"\n')
paths=['tools/E1010_selection_A.py','tools/E1010_selection_B.py','tools/E1010_owned_inputs.py','tools/qualify_E1010_selection_OP.py'];io.write(io.BASE+'/selection_qualification.json',dict(utc=io.now(),status='PASS',positive_exact8=True,refusals=bad,no_actual_selection_names_or_members_read=True,bindings={p:io.sha(p)for p in paths}));print('E1010 exact closed-default selection/role/identity/frame checks PASS',len(bad))
