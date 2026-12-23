from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
archive=R/'results/E1000/v1/prebuild/finite_v2';archive.mkdir(parents=True,exist_ok=False)
paths=['tools/E1000_frame_A.py','tools/E1000_frame_B.py'];prior={p:sha(p)for p in paths}
for p in paths:
 f=R/p;old=f.read_bytes();(archive/f.name).open('xb').write(old);s=old.decode()
 if p.endswith('_A.py'):s=s.replace('import json,hashlib','import json,hashlib,math',1).replace("if isinstance(x,str):x.encode('utf8')","if type(x)is float and not math.isfinite(x):raise ValueError('nonfinite numeric value')\n  if isinstance(x,str):x.encode('utf8')",1)
 else:s=s.replace('import json,hashlib,datetime','import json,hashlib,datetime,math',1).replace("if type(v)is str:v.encode('utf-8')","if isinstance(v,float)and not math.isfinite(v):raise ValueError('nonfinite numeric value')\n  if type(v)is str:v.encode('utf-8')",1)
 ast.parse(s);f.write_bytes(s.encode())
q=(R/'tools/qualify_E1000_OP.py').read_text();q=q.replace("write('results/E1000/v1/qualification.json'", "check('numeric overflow',base,['strict_wrapper_JSON'],raw=b'1e9999')\ncheck('nested numeric overflow',base,['strict_original_JSON'],original=b'{\"x\":1e9999}')\ncheck('surrogate key',base,['strict_wrapper_JSON'],raw=b'{\"\\\\ud800\":0}')\nwrite('results/E1000/v1/qualification_v2.json'",1).replace("'tools/qualify_E1000_OP.py'","'tools/qualify_E1000_v2_OP.py'")
ast.parse(q);(R/'tools/qualify_E1000_v2_OP.py').open('x',encoding='utf8').write(q)
write('data/metadata/E1000_finite_v2_preparation.json',dict(utc=now(),before_actual_cached_analysis=True,prior_bindings=prior,current_bindings={p:sha(p)for p in paths},original_qualification_retained=True,reason='Add numeric overflow nonfinite refusal before source; no changed scientific predicate'))
print('E1000 original code/result archived; prospective finite-number refusal prepared.')
