"""Write a checkpoint through a verified in-memory archive and same-folder rename."""
from pathlib import Path
import io,os,hashlib,zipfile
import numpy as np

def verified_npz(path,arrays):
 path=Path(path);tmp=path.with_name(path.name+'.pending');assert not path.exists() and not tmp.exists();path.parent.mkdir(parents=True,exist_ok=True)
 if not arrays or any(not isinstance(k,str) or not k.replace('_','').isalnum() for k in arrays):raise ValueError('literal nonempty array keys required')
 buf=io.BytesIO();np.savez_compressed(buf,**arrays);data=buf.getvalue();expected=hashlib.sha256(data).hexdigest()
 with zipfile.ZipFile(io.BytesIO(data)) as z:
  if z.testzip() is not None:raise ValueError('in-memory archive CRC failed')
 with np.load(io.BytesIO(data),allow_pickle=False) as z:
  if set(z.files)!=set(arrays) or any(not np.array_equal(z[k],arrays[k],equal_nan=True) for k in arrays):raise ValueError('in-memory array roundtrip failed')
 with tmp.open('xb') as f:
  if f.write(data)!=len(data):raise OSError('short checkpoint write')
  f.flush();os.fsync(f.fileno())
 if hashlib.sha256(tmp.read_bytes()).hexdigest()!=expected:raise OSError('written checkpoint hash differs')
 os.replace(tmp,path)
 if hashlib.sha256(path.read_bytes()).hexdigest()!=expected:raise OSError('renamed checkpoint hash differs')
 return dict(bytes=len(data),sha256=expected)
