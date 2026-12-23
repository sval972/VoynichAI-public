from pathlib import Path
import sys,json,runpy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E876_io as io
mode,source,out,receipt=sys.argv[1:];assert io.synthetic(source) and io.synthetic(out) and io.synthetic(receipt);data=io.read(source)['inputs'];target=io.local(data['source']);assert target.stat().st_size!=data['source_bytes'];original=Path.read_bytes;reads=[]
def guarded(path):
 if path==target:reads.append(str(path));raise RuntimeError('SYNTHETIC_FORBIDDEN_SOURCE_BODY_READ')
 return original(path)
Path.read_bytes=guarded;sys.argv=['tools/E876_worker.py',mode,source,out]
try:runpy.run_path(str(R/'tools/E876_worker.py'),run_name='__main__')
except AssertionError:assert not reads and not io.local(out).exists()
else:raise AssertionError('size gate did not stop')
finally:Path.read_bytes=original
io.write(receipt,dict(utc=io.now(),mode=mode,source_body_reads=reads,size_gate_refused_before_body_read=True,no_device_calls=True));print('Current frozen worker refused size before source body read')
