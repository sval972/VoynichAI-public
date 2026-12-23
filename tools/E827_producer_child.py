from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E827_io as io
from tools.E827_model import inspect
source,out=sys.argv[1:];v=inspect(io.local(source));data=(json.dumps(v,indent=2,allow_nan=False)+'\n').encode('utf8');assert len(data)<=1048576
with io.local(out).open('xb') as f:f.write(data)
print(json.dumps(dict(status=v['status'],images=len(v['images']),image_decode_attempts=v['image_decode_attempts'])))
