"""Strict non-ZIP64 directory and selected-member checks for public range acquisition."""
import struct,zlib
from pathlib import PurePosixPath

def directory(tail,origin,total):
 pos=tail.rfind(b'PK\x05\x06');assert pos>=0 and pos+22<=len(tail)
 e=struct.unpack_from('<4s4H2IH',tail,pos);assert not e[1] and not e[2] and e[3]==e[4] and e[4]<65535
 assert e[5]<0xffffffff and e[6]<0xffffffff and pos+22+e[7]==len(tail) and origin+len(tail)==total
 begin=e[6]-origin;assert begin>=0 and begin+e[5]==pos
 rows=[];i=begin
 while i<pos:
  x=struct.unpack_from('<4s6H3I5H2I',tail,i);assert x[0]==b'PK\x01\x02';n,extra,comment=x[10:13];end=i+46+n+extra+comment;assert end<=pos
  name=tail[i+46:i+46+n].decode('utf-8' if x[3]&2048 else 'cp437');path=PurePosixPath(name)
  assert not path.is_absolute() and '..' not in path.parts and '\\' not in name and not x[3]&1 and not x[13] and x[4] in [0,8]
  assert max(x[8],x[9],x[16])<0xffffffff
  rows.append(dict(path=name,flags=x[3],method=x[4],crc32=x[7],compressed_bytes=x[8],bytes=x[9],offset=x[16]));i=end
 assert len(rows)==e[4] and len({r['path'] for r in rows})==len(rows)
 return dict(total_bytes=total,directory_offset=e[6],directory_bytes=e[5],entries=rows)

def local_header(data,entry):
 assert len(data)==30;x=struct.unpack('<4s5H3I2H',data);assert x[0]==b'PK\x03\x04' and x[2]==entry['flags'] and x[3]==entry['method']
 if not x[2]&8:assert (x[6],x[7],x[8])==(entry['crc32'],entry['compressed_bytes'],entry['bytes'])
 return x[9],x[10]

def member(header,remainder,entry):
 n,extra=local_header(header,entry);assert len(remainder)==n+extra+entry['compressed_bytes']
 assert remainder[:n].decode('utf-8' if entry['flags']&2048 else 'cp437')==entry['path']
 body=remainder[n+extra:]
 if entry['method']==8:
  d=zlib.decompressobj(-15);data=d.decompress(body,entry['bytes']+1);assert d.eof and not d.unused_data and not d.unconsumed_tail
 else:data=body
 assert len(data)==entry['bytes'] and zlib.crc32(data)==entry['crc32'];return data
