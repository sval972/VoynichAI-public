from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E850_io as io
from tools.E850_entity_hash_v2 import audit
asset=int(sys.argv[1]);out,raw=sys.argv[2:]
if not io.synthetic(out):io.verify()
value=audit(out,raw,asset,out+f'/reference_hash_{asset:02}');io.write(out+f'/asset_{asset:02}_audit.json',dict(utc=io.now(),value=value));print('Independent entity and binary hash check ended')
