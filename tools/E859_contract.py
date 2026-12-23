import io,zipfile,hashlib,ast,binascii
from tools.E844_io import scalar

def outline(text):
 tree=ast.parse(text);out=[]
 for n in tree.body:
  if isinstance(n,(ast.Import,ast.ImportFrom)):
   out.append(dict(kind=type(n).__name__,module=getattr(n,'module',None),level=getattr(n,'level',None),names=[dict(name=a.name,asname=a.asname) for a in n.names],line=n.lineno,end=n.end_lineno))
  elif isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):
   out.append(dict(kind=type(n).__name__,name=n.name,line=n.lineno,end=n.end_lineno,methods=[dict(name=x.name,line=x.lineno,end=x.end_lineno) for x in n.body if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef))] if isinstance(n,ast.ClassDef) else []))
 return out

def inspect(raw,rows,fixed):
 if len(raw)>2097152 or len(fixed)!=6:raise ValueError('input/fixed bounds')
 result=[];total=0
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  for item in fixed:
   name=item['path'];matches=[r for r in rows if r['name']==name]
   if len(matches)!=1 or not item['present']:raise ValueError('one registered member')
   r=matches[0];infos=[f for f in z.infolist() if f.orig_filename==name]
   if len(infos)!=1:raise ValueError('duplicate/missing member')
   f=infos[0]
   if (f.header_offset,f.flag_bits,f.compress_type,f.file_size,f.compress_size,format(f.CRC,'08x'),name.encode('ascii').hex())!=(r['local_header_offset'],r['flags'],r['compression'],r['uncompressed_bytes'],r['compressed_bytes'],r['CRC32'],r['raw_name_hex']):raise ValueError('inventory mismatch')
   if f.file_size>32768:raise ValueError('member bound')
   with z.open(f) as stream:b=stream.read(f.file_size+1)
   total+=len(b)
   if total>120000 or len(b)!=item['bytes'] or len(b)!=f.file_size or hashlib.sha256(b).hexdigest()!=item['SHA256'] or hashlib.sha256(b).hexdigest()!=r['SHA256'] or binascii.crc32(b)&0xffffffff!=f.CRC:raise ValueError('payload identity/bounds')
   text=scalar(b.decode('utf8',errors='strict'));result.append(dict(path=name,bytes=len(b),SHA256=hashlib.sha256(b).hexdigest(),source_text=text,outline=outline(text),raw_bytes_hex=b.hex()))
 return result
