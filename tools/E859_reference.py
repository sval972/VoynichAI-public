import struct,zlib,hashlib,binascii,ast
from tools.E844_io import scalar

def outline(text):
 result=[]
 for node in ast.parse(text).body:
  kind=type(node).__name__
  if kind in ('Import','ImportFrom'):result.append({'kind':kind,'module':getattr(node,'module',None),'level':getattr(node,'level',None),'names':[{'name':a.name,'asname':a.asname} for a in node.names],'line':node.lineno,'end':node.end_lineno})
  elif kind in ('ClassDef','FunctionDef','AsyncFunctionDef'):
   methods=[]
   if kind=='ClassDef':
    for child in node.body:
     if type(child).__name__ in ('FunctionDef','AsyncFunctionDef'):methods.append({'name':child.name,'line':child.lineno,'end':child.end_lineno})
   result.append({'kind':kind,'name':node.name,'line':node.lineno,'end':node.end_lineno,'methods':methods})
 return result

def inspect(raw,rows,fixed):
 if len(raw)>2**21 or len(fixed)!=6:raise ValueError('bounded input')
 total=0;result=[]
 for item in fixed:
  matches=[x for x in rows if x['name']==item['path']]
  if len(matches)!=1 or not item['present']:raise ValueError('fixed path')
  r=matches[0];pos=r['local_header_offset']
  if pos<0 or pos+30>len(raw) or raw[pos:pos+4]!=b'PK\x03\x04':raise ValueError('local bounds/signature')
  v=struct.unpack_from('<5H3I2H',raw,pos+4);version,flags,method,clock,date,crc,compressed,size,namelen,extralen=v;start=pos+30+namelen+extralen;end=start+r['compressed_bytes']
  if flags!=r['flags'] or method!=r['compression'] or method not in (0,8) or flags&~0x808 or raw[pos+30:pos+30+namelen].hex()!=r['raw_name_hex'] or raw[pos+30:pos+30+namelen]!=item['path'].encode('ascii') or end>len(raw):raise ValueError('local identity')
  if not flags&8 and (crc,compressed,size)!=(int(r['CRC32'],16),r['compressed_bytes'],r['uncompressed_bytes']):raise ValueError('declared values')
  if flags&8 and any(a not in (0,b) for a,b in zip((crc,compressed,size),(int(r['CRC32'],16),r['compressed_bytes'],r['uncompressed_bytes']))):raise ValueError('descriptor local values')
  expected=r['uncompressed_bytes']
  if expected>32768:raise ValueError('member cap')
  packed=raw[start:end]
  if method==0:payload=packed
  else:
   d=zlib.decompressobj(-15);payload=d.decompress(packed,expected+1)
   if not d.eof or d.unused_data or d.unconsumed_tail:raise ValueError('bounded stream')
  total+=len(payload);digest=hashlib.sha256(payload).hexdigest()
  if total>120000 or len(payload)!=expected or len(payload)!=item['bytes'] or digest!=item['SHA256'] or digest!=r['SHA256'] or binascii.crc32(payload)&0xffffffff!=int(r['CRC32'],16):raise ValueError('payload identity')
  text=scalar(payload.decode('utf8',errors='strict'));result.append(dict(path=item['path'],bytes=len(payload),SHA256=digest,source_text=text,outline=outline(text),raw_bytes_hex=payload.hex()))
 return result
