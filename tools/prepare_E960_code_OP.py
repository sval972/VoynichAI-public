from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E960_io as io
r=io.read(io.REG)
for p,h in r['bindings'].items():assert io.sha(p)==h,p
paths=sorted(p.relative_to(R).as_posix()for p in(R/'tools').glob('*E960*.py'))
for p in paths:ast.parse(io.local(p).read_text('utf8'))
for p in ['raw','run','independent_audit.json']:assert not io.local(io.BASE+'/'+p).exists()
io.write('data/metadata/E960_code_preparation.json',dict(utc=io.now(),code_bindings={p:io.sha(p)for p in paths},before_qualification_or_historical_frame=True,no_actual_map_resolution_or_historical_blob_or_recorded_hash_comparison=True,actual_BUILD_reserved_after_permit=True));print('E960 source-free syntax and stage-code preparation complete; historical comparison not run.')
