import gzip,hashlib,json,re
from tools import E1008_io as io
from tools.E1000_frame_A import parse
from tools.E991_ledger_io import canonical
INTS='index original_name_bytes flags compression_method reported_CRC32 reported_compressed_bytes reported_uncompressed_bytes reported_local_header_offset create_version create_system extract_version reserved start_disk internal_attr external_attr extra_bytes member_comment_bytes'.split()
BOOLS='compression_supported directory_by_name directory_by_attr reported_symlink reported_special_file safe_relative_path UnicodePath_extra_present'.split()
STRINGS='name name_encoding original_name_hex original_name_SHA256 extra_SHA256 member_comment_SHA256'.split()
KEYS=set(INTS+BOOLS+STRINGS+['DOS_derived_date_time','UNIX_file_type_bits','extra_types'])
def member(v):
 if type(v)is not dict or set(v)!=KEYS:raise ValueError('member schema')
 if any(type(v[k])is not int or not 0<=v[k]<=0xffffffff for k in INTS)or any(type(v[k])is not bool for k in BOOLS)or any(type(v[k])is not str for k in STRINGS):raise ValueError('member exact types')
 name=v['name'];enc='utf-8'if v['flags']&2048 else'cp437'
 if not 1<=len(name)<=1024 or '\0'in name or v['name_encoding']!=enc:raise ValueError('name contract')
 b=name.encode(enc)
 if v['original_name_bytes']!=len(b)or v['original_name_hex']!=b.hex()or v['original_name_SHA256']!=hashlib.sha256(b).hexdigest():raise ValueError('raw original name')
 for k in ['original_name_SHA256','extra_SHA256','member_comment_SHA256']:
  if re.fullmatch('[0-9a-f]{64}',v[k])is None:raise ValueError('hash type')
 if type(v['extra_types'])is not list or any(type(n)is not int or not 0<=n<=65535 for n in v['extra_types']):raise ValueError('extra types')
 if type(v['DOS_derived_date_time'])is not list or len(v['DOS_derived_date_time'])!=6 or any(type(n)is not int or n<0 for n in v['DOS_derived_date_time']):raise ValueError('date metadata')
 mode=((v['external_attr']>>16)&0o170000)if v['create_system']==3 else None
 if v['UNIX_file_type_bits']!=mode or v['UNIX_file_type_bits']is not None and type(v['UNIX_file_type_bits'])is not int:raise ValueError('mode metadata')
 directory=name.endswith('/');safe=not name.startswith('/')and '\\'not in name and ':'not in name and not any(ord(c)<32 or ord(c)==127 for c in name)and all(p not in ['','.','..']for p in(name[:-1]if directory else name).split('/'))
 checks=dict(directory_by_name=directory,directory_by_attr=bool(v['external_attr']&16)or mode==0o040000,reported_symlink=mode==0o120000,reported_special_file=mode not in [None,0,0o100000,0o040000,0o120000],safe_relative_path=safe,compression_supported=v['compression_method']in [0,8],UnicodePath_extra_present=0x7075 in v['extra_types'])
 if any(v[k]!=x for k,x in checks.items()):raise ValueError('consulted metadata inconsistency')
 return v
def load(desc,expected_counts):
 if type(expected_counts)is not list or len(expected_counts)!=2 or any(type(n)is not int or not 0<=n<=65534 for n in expected_counts):raise ValueError('expected counts')
 if type(desc)is not dict or set(desc)!={'path','receipt','path_SHA256','receipt_SHA256'}:raise ValueError('descriptor')
 if io.sha(desc['path'])!=desc['path_SHA256']or io.sha(desc['receipt'])!=desc['receipt_SHA256']:raise ValueError('input identity')
 raw_receipt=io.local(desc['receipt']).read_bytes()
 if len(raw_receipt)>4096:raise ValueError('receipt cap')
 r=parse(raw_receipt)
 if set(r)!=set('status rows decoded_bytes decoded_SHA256 compressed_bytes compressed_SHA256'.split())or r['status']!='COMPLETE':raise ValueError('complete receipt')
 for k in ['rows','decoded_bytes','compressed_bytes']:
  if type(r[k])is not int or r[k]<0:raise ValueError('receipt count')
 if r['rows']>131068 or r['decoded_bytes']>128*2**20 or io.local(desc['path']).stat().st_size!=r['compressed_bytes']or desc['path_SHA256']!=r['compressed_SHA256']:raise ValueError('receipt bounds')
 rows=[];counts=[0,0];last=0;digest=hashlib.sha256();size=0
 with gzip.open(io.local(desc['path']),'rb')as f:
  while True:
   line=f.readline(2**20+1)
   if not line:break
   size+=len(line)
   if len(line)>2**20 or not line.endswith(b'\n')or size>128*2**20:raise ValueError('row/logical cap')
   digest.update(line);x=parse(line)
   if type(x)is not dict or set(x)!={'slot','member'}or type(x['slot'])is not int or x['slot']not in [0,1]or x['slot']<last:raise ValueError('slot frame')
   slot=x['slot'];last=slot;v=member(x['member'])
   if v['index']!=counts[slot]or canonical(x)!=line:raise ValueError('source order/canonical row')
   counts[slot]+=1;rows.append(x)
   if len(rows)>131068:raise ValueError('row count cap')
 if counts!=expected_counts or len(rows)!=r['rows']or size!=r['decoded_bytes']or digest.hexdigest()!=r['decoded_SHA256']:raise ValueError('complete receipt/expected source rows')
 if io.sha(desc['path'])!=desc['path_SHA256']or io.sha(desc['receipt'])!=desc['receipt_SHA256']:raise ValueError('input changed')
 return rows
