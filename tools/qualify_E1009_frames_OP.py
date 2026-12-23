from pathlib import Path
import sys,json,hashlib,gzip,zlib,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1009_io as io
from tools.E1009_metadata_A import project as A
from tools.E1009_metadata_B import project as B
from tools.E1009_owned_inputs import bind
from tools.E991_ledger_io import canonical
root=io.BASE+'/qualification/frames';io.local(root).mkdir(parents=True,exist_ok=False);cases=[]
def refuse(name,change=None,plain=None,compression=None,receipt=None,descriptor=None,profile_change=None):
 ds,profile=bind(root+'/'+name)
 if profile_change:profile_change(profile)
 for role,d in ds.items():
  decoded=gzip.decompress(io.local(d['path']).read_bytes());records=[json.loads(line)for line in decoded.splitlines()]
  if change:change(records);decoded=b''.join(canonical(r)for r in records)
  if plain is not None:decoded=plain
  encoded=gzip.compress(decoded,mtime=0)
  if compression:encoded=compression(encoded)
  io.local(d['path']).write_bytes(encoded);r=dict(status='COMPLETE',rows=decoded.count(b'\n'),decoded_bytes=len(decoded),decoded_SHA256=hashlib.sha256(decoded).hexdigest(),compressed_bytes=len(encoded),compressed_SHA256=hashlib.sha256(encoded).hexdigest())
  if receipt:receipt(r)
  io.local(d['receipt']).write_text(json.dumps(r)+'\n',encoding='utf8');d.update(path_SHA256=io.sha(d['path']),receipt_SHA256=io.sha(d['receipt']))
  if descriptor:descriptor(d)
  f=A if role=='A'else B
  try:f(d,profile)
  except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError,OSError,EOFError,zlib.error):pass
  else:raise AssertionError((name,role))
 cases.append(name)
def pair(records):return next(r for r in records if r['record_type']=='pair')
def group(records):return next(r for r in records if r['record_type']=='group')
for name,change in [('slotbool',lambda rs:rs[0].update(slot=False)),('indexgap',lambda rs:rs[0].update(index=1)),('kind_none',lambda rs:rs[0].update(kind=None)),('reasonbool',lambda rs:rs[0].update(reasons=[True])),('candidate_ref_changed',lambda rs:rs[0].update(key=['Latin','character00','OTHER'])),('classification_key_type',lambda rs:rs[0].update(key=['Latin',True,'sample00'])),('classification_extra',lambda rs:rs[0].update(extra=1)),('pair_index_crossref',lambda rs:pair(rs).update(image_indices=[1])),('pair_index_bool',lambda rs:pair(rs).update(image_indices=[False])),('pair_flag',lambda rs:pair(rs).update(unique_pair=False)),('pair_key',lambda rs:pair(rs).update(key=['Latin','character00','OTHER'])),('pair_extra',lambda rs:pair(rs).update(extra=1)),('group_count',lambda rs:group(rs).update(union_keys=3)),('group_bool',lambda rs:group(rs).update(image_candidates=True)),('group_key',lambda rs:group(rs).update(key=['Latin','OTHER'])),('group_extra',lambda rs:group(rs).update(extra=1))]:refuse(name,change=change)
def swap_phase(rs):
 i=next(i for i,r in enumerate(rs)if r['record_type']=='pair');rs[i-1],rs[i]=rs[i],rs[i-1]
def swap_groups(rs):
 ix=[i for i,r in enumerate(rs)if r['record_type']=='group'];rs[ix[0]],rs[ix[1]]=rs[ix[1]],rs[ix[0]]
refuse('phase_regression',change=swap_phase);refuse('group_order',change=swap_groups)
for name,plain in [('duplicateJSON',b'{"record_type":"pair","record_type":"group"}\n'),('NaN',b'NaN\n'),('overflow',b'1e9999\n'),('surrogate',b'"\\ud800"\n'),('invalidUTF8',b'"\xff"\n'),('trailingJSON',b'{}{}\n'),('line_overcap',b' '*(2**20+1)+b'{}\n')]:refuse(name,plain=plain)
refuse('CRC',compression=lambda b:b[:-8]+bytes([b[-8]^1])+b[-7:]);refuse('EOF',compression=lambda b:b[:-1]);refuse('tail',compression=lambda b:b+b'junk')
for name,change in [('receiptbool',lambda r:r.update(rows=True)),('logical_cap',lambda r:r.update(decoded_bytes=16*2**20+1)),('row_cap',lambda r:r.update(rows=100001)),('wrong_decoded_hash',lambda r:r.update(decoded_SHA256='0'*64)),('partial',lambda r:r.update(status='PARTIAL'))]:refuse(name,receipt=change)
refuse('descriptor_hash',descriptor=lambda d:d.update(path_SHA256='0'*64));refuse('profile_sourcebool',profile_change=lambda p:p['source_counts'].__setitem__(0,True));refuse('profile_count_mismatch',profile_change=lambda p:p['record_counts'].update(pair=9))
paths=['tools/E1009_frame_A.py','tools/E1009_frame_B.py','tools/E1009_certificate_A.py','tools/E1009_certificate_B.py','tools/E1009_metadata_A.py','tools/E1009_metadata_B.py','tools/E1009_owned_inputs.py','tools/qualify_E1009_frames_OP.py']
io.write(io.BASE+'/frames_qualification.json',dict(utc=io.now(),status='PASS',refusals=cases,no_actual_cached_candidate_decodes=True,bindings={p:io.sha(p)for p in paths}));print('E1009 full certificate/receipt/CRC/EOF/type/cap refusals PASS',len(cases))
