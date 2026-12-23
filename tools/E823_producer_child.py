from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E823_io as io
from tools.E823_model import output
source,out=sys.argv[1:];v=output(io.read(source));data=(json.dumps(v,indent=2)+'\n').encode('utf8');assert len(data)<=1048576
with io.local(out).open('xb') as f:f.write(data)
print('Finite ui certificate written; no new pronunciation inferred.')
