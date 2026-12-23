import io,zipfile,csv,hashlib,base64,struct
DIST='open_clip_torch-2.24.0.dist-info'
def defaults():
 files={DIST+'/METADATA':b'Metadata-Version: 2.1\nName: open-clip-torch\nVersion: 2.24.0\nRequires-Python: >=3.7\nRequires-Dist: torch >=1.9.0\nRequires-Dist: optional; extra == "training"\nLicense-File: LICENSE\nClassifier: SYNTHETIC\n\nDESCRIPTION BODY NOT REVIEWED\n',DIST+'/WHEEL':b'Wheel-Version: 1.0\nGenerator: SYNTHETIC\nRoot-Is-Purelib: true\nTag: py3-none-any\n',DIST+'/LICENSE':'SYNTHETIC LICENSE العربية 🙂\nNot actual software terms.\n'.encode()}
 files.update({'open_clip/'+n:b'# SYNTHETIC CODE BYTES ONLY, NEVER EXECUTED\n' for n in ['__init__.py','factory.py','transform.py','tokenizer.py','model.py','pretrained.py']});return files
class Nonseekable(io.BytesIO):
 def seek(self,*args):raise io.UnsupportedOperation('SYNTHETIC unseekable')
 def seekable(self):return False
def make(files=None,compression=zipfile.ZIP_DEFLATED,descriptor=False,record_change=None,extra=b'',attributes=None,duplicate=None):
 files=defaults() if files is None else files.copy();rows=[]
 for name,b in sorted(files.items()):
  if not name.endswith('/'):rows.append([name,'sha256='+base64.urlsafe_b64encode(hashlib.sha256(b).digest()).decode().rstrip('='),str(len(b))])
 rows.append([DIST+'/RECORD','',''])
 if record_change is not None:record_change(rows)
 text=io.StringIO(newline='');csv.writer(text).writerows(rows);files[DIST+'/RECORD']=text.getvalue().encode();sink=Nonseekable() if descriptor else io.BytesIO()
 with zipfile.ZipFile(sink,'w',compression=compression) as z:
  for name,b in files.items():
   info=zipfile.ZipInfo(name);info.compress_type=compression;info.create_system=3;info.external_attr=((0o40755<<16)|16) if name.endswith('/') else (0o100644<<16);info.extra=extra
   if attributes is not None and name==attributes[0]:info.external_attr=attributes[1]
   z.writestr(info,b)
  if duplicate is not None:z.writestr(duplicate,files[duplicate])
 return sink.getvalue()
def locations(raw):
 end=raw.rfind(b'PK\x05\x06');pos=struct.unpack_from('<I',raw,end+16)[0];out=[]
 while pos<end:
  n,x,c=struct.unpack_from('<HHH',raw,pos+28);name=raw[pos+46:pos+46+n];local=struct.unpack_from('<I',raw,pos+42)[0];out.append((name.decode('utf8'),pos,local));pos+=46+n+x+c
 return out,end
