import io as buffers,zipfile,copy
from tools import E1037_io as io
from tools.E1007_zip_A import inspect_zip as A
from tools.E1007_zip_B import inspect_zip as B
class Stream(buffers.BytesIO):
 def seekable(self):return False
 def seek(self,*args):raise buffers.UnsupportedOperation('owned descriptor fixture')
def bind(root,names=None,method=8,streaming=False,large=False):
 io.local(root).mkdir(parents=True,exist_ok=False);b=Stream()if streaming else buffers.BytesIO();names=['uji2.names','ujipenchars2.txt']if names is None else names
 with zipfile.ZipFile(b,'w',compression=method)as z:
  for i,n in enumerate(names):
   v=zipfile.ZipInfo(n,(2000,1,1,0,0,0));v.create_system=3;v.external_attr=0o100644<<16;v.compress_type=method;z.writestr(v,b'\0'*((8*2**20+1)if large and i==1 else 13)+b'OWNED\xff')
 raw=b.getvalue();path=root+'/archive.zip';io.local(path).open('xb').write(raw);a=A(raw);assert a==B(raw);p=copy.deepcopy(io.read(io.SPEC));p['archive']=dict(path=path,bytes=len(raw),SHA256=io.sha(path),directory_count=2,directory_fingerprint=a['all_derived_members_UTF8_SHA256']);return p
def mutate(p,offset,data):
 path=io.local(p['archive']['path']);b=bytearray(path.read_bytes());b[offset:offset+len(data)]=data;path.write_bytes(b);p['archive'].update(bytes=len(b),SHA256=io.sha(p['archive']['path']));return p
