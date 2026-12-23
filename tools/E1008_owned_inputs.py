import hashlib,copy
from tools import E1008_io as io
from tools.E991_ledger_io import Writer
def member(name,index=0,mode=0o100644,method=0,unicode_extra=False):
 enc='utf-8'if any(ord(c)>127 for c in name)else'cp437';raw=name.encode(enc);t=mode&0o170000;directory=name.endswith('/');safe=not name.startswith('/')and '\\'not in name and ':'not in name and not any(ord(c)<32 or ord(c)==127 for c in name)and all(p not in ['','.','..']for p in(name[:-1]if directory else name).split('/'));empty=hashlib.sha256(b'').hexdigest()
 return dict(index=index,name=name,name_encoding=enc,original_name_bytes=len(raw),original_name_hex=raw.hex(),original_name_SHA256=hashlib.sha256(raw).hexdigest(),flags=2048 if enc=='utf-8'else 0,compression_method=method,compression_supported=method in [0,8],reported_CRC32=0,reported_compressed_bytes=1,reported_uncompressed_bytes=1,reported_local_header_offset=0,create_version=20,create_system=3,extract_version=20,reserved=0,start_disk=0,internal_attr=0,external_attr=mode<<16,DOS_derived_date_time=[2026,1,1,0,0,0],directory_by_name=directory,directory_by_attr=t==0o040000,UNIX_file_type_bits=t,reported_symlink=t==0o120000,reported_special_file=t not in [0,0o100000,0o040000,0o120000],safe_relative_path=safe,UnicodePath_extra_present=unicode_extra,extra_types=[0x7075]if unicode_extra else[],extra_bytes=0,extra_SHA256=empty,member_comment_bytes=0,member_comment_SHA256=empty)
def rows(keys=None):
 keys=[('OwnedAlphabet','character01','sample01')]if keys is None else keys;out=[]
 for slot,(root,ext)in enumerate(zip(['images_background','strokes_background'],['.png','.txt'])):
  for index,key in enumerate(keys):out.append(dict(slot=slot,member=member(root+'/'+'/'.join(key)+ext,index)))
 return out
def bind(root,records=None):
 assert io.local(root).is_relative_to(io.local(io.BASE+'/qualification'));io.local(root).mkdir(parents=True,exist_ok=False);records=rows()if records is None else records;descs={};counts=[sum(r['slot']==n for r in records)for n in [0,1]]
 for role in ['A','B']:
  path=root+'/'+role+'.jsonl.gz';rp=root+'/'+role+'_receipt.json';w=Writer(io.local(path),128*2**20)
  for row in records:w.add(row)
  io.write(rp,w.receipt());descs[role]=dict(path=path,receipt=rp,path_SHA256=io.sha(path),receipt_SHA256=io.sha(rp))
 return descs,counts
