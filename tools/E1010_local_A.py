import struct,hashlib
def inspect(raw,row,central):
 if type(raw)is not bytes or len(raw)>40*2**20 or type(central)is not int or not 0<=central<=len(raw):raise ValueError('archive/local frame')
 pos=row['reported_local_header_offset'];name=bytes.fromhex(row['original_name_hex'])
 if type(pos)is not int or pos<0 or pos+30>central or raw[pos:pos+4]!=b'PK\x03\x04':raise ValueError('local signature/range')
 sig,version,flags,method,time,date,crc,compressed,uncompressed,nlen,xlen=struct.unpack_from('<4s5H3I2H',raw,pos)
 if flags not in [0,8,2048,2056]or flags!=row['flags']or method not in [0,8]or method!=row['compression_method']or version!=row['extract_version']+(row['reserved']<<8):raise ValueError('local fields/flags/method')
 y,m,d,h,minute,second=row['DOS_derived_date_time']
 if time!=(h<<11)|(minute<<5)|(second//2):raise ValueError('local time')
 if date!=((y-1980)<<9)|(m<<5)|d:raise ValueError('local date')
 if nlen!=len(name)or pos+30+nlen+xlen>central or raw[pos+30:pos+30+nlen]!=name:raise ValueError('raw local name/extra span')
 extra=raw[pos+30+nlen:pos+30+nlen+xlen];types=[];i=0
 while i<len(extra):
  if i+4>len(extra):raise ValueError('local extra prefix')
  typ,n=struct.unpack_from('<HH',extra,i);i+=4
  if i+n>len(extra)or typ in [1,0x7075]:raise ValueError('unsupported local extra')
  types.append(typ);i+=n
 expected=[row['reported_CRC32'],row['reported_compressed_bytes'],row['reported_uncompressed_bytes']]
 if flags&8:
  if any(v not in [0,w]for v,w in zip([crc,compressed,uncompressed],expected)):raise ValueError('descriptor-mode local values')
 elif [crc,compressed,uncompressed]!=expected:raise ValueError('local declared CRC/size')
 start=pos+30+nlen+xlen;end=start+row['reported_compressed_bytes']
 if end>central:raise ValueError('compressed selected span')
 descriptor=b''
 if flags&8:
  matches=[]
  if end+12<=central and list(struct.unpack_from('<III',raw,end))==expected:matches.append(raw[end:end+12])
  if end+16<=central and raw[end:end+4]==b'PK\x07\x08'and list(struct.unpack_from('<III',raw,end+4))==expected:matches.append(raw[end:end+16])
  if len(matches)!=1:raise ValueError('unique complete data descriptor')
  descriptor=matches[0]
 return dict(local_header_offset=pos,payload_offset=start,compressed_end=end,local_extra_bytes=xlen,local_extra_SHA256=hashlib.sha256(extra).hexdigest(),local_extra_types=types,data_descriptor_bytes=len(descriptor),data_descriptor_SHA256=hashlib.sha256(descriptor).hexdigest(),raw_local_name_verified=True,local_central_selected_fields_verified=True)
