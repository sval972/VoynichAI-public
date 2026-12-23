from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E893_io as io
p=io.local('tools/E893_runtime.py');s=p.read_text(encoding='utf8');archive=io.BASE+'/pre_freeze_editions/E893_runtime_before_explicit_finite_norm_checks.py.bin';io.local(archive).open('xb').write(p.read_bytes())
for name in ['text','embedding']:
 old='bool(('+name+'.norm(dim=-1)>0).all())';new=old+' and bool(torch.isfinite('+name+'.norm(dim=-1)).all())';assert s.count(old)==1;s=s.replace(old,new)
ast.parse(s);p.write_bytes(s.encode('utf8'));print('E893 finite positive F32 norms required explicitly before cosine; scientific thresholds unchanged')
