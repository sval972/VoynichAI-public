from pathlib import Path
import ast
R=Path(__file__).resolve().parents[1]
for old,new,base in [('E885_preflight.py','E889_preflight.py','E885'),('prepare_E885_parents_OP.py','prepare_E889_parents_OP.py','E885'),('run_E886_final.py','run_E889_final.py','E886'),('record_E886_reading.py','record_E889_reading.py','E886')]:
 s=(R/'tools'/old).read_text(encoding='utf8').replace(base,'E889')
 if old=='prepare_E885_parents_OP.py':s=s.replace('io.preserve_E884();','from tools.E888_io import preserve\npreserve();')
 ast.parse(s);(R/'tools'/new).open('x',encoding='utf8').write(s)
print('E889 explicit parent/readiness and final/reader support created')
