from pathlib import Path
import sys,os,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E936_io as io
from tools.E936_pixels import produce,verify
from tools.E282_process_memory import memory
import PIL,PIL.Image,PIL._imaging,numpy
role,case_path,dest,mode=sys.argv[1:];assert role in ['A','B']and mode in ['actual','qualification']
if mode=='actual':io.permit();assert case_path=='data/metadata/E936_actual_pixel_case.json'
else:assert io.local(case_path).is_relative_to(R/(io.BASE+'/qualification'))and io.local(dest).is_relative_to(R/(io.BASE+'/qualification'))
c=io.read(case_path)
if mode=='qualification':assert all(io.local(c[k]).is_relative_to(R/(io.BASE+'/qualification'))for k in ['source','view_path'])
source=io.local(c['source']);out=io.local(c['view_path']);assert source.stat().st_size==c['source_bytes']and io.sha(c['source'])==c['source_SHA256']
if role=='A':assert not out.exists()
status='COMPLETE';error=None;result=None
try:result=(produce if role=='A'else verify)(source,out,c)
except(ValueError,TypeError,KeyError):status='REFUSED';error='PIXEL_CONTRACT_REFUSED'
assert io.sha(c['source'])==c['source_SHA256']
runtime_paths=[sys.executable,PIL.__file__,PIL.Image.__file__,PIL._imaging.__file__,numpy.__file__]
io.write(dest,dict(role=role,pid=os.getpid(),parent_pid=os.getppid(),case_SHA256=io.sha(case_path),status=status,error=error,result=result,memory=memory(),runtime_files=[dict(path=p,sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest())for p in runtime_paths],versions=dict(Pillow=PIL.__version__,NumPy=numpy.__version__),shared_JPEGdecoder_not_independent_physical_truth=True,source_views=0))
