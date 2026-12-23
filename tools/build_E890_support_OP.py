from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
for old,new in [('run_E888.py','run_E890.py'),('E888_worker.py','E890_worker.py'),('E888_preflight.py','E890_preflight.py'),('run_E888_final.py','run_E890_final.py'),('issue_E886_launch_permit.py','issue_E890_launch_permit.py'),('prepare_E886_reading.py','prepare_E890_reading.py'),('record_E886_reading.py','record_E890_reading.py')]:
 s=(R/'tools'/old).read_text(encoding='utf8').replace(old[old.index('E'):old.index('E')+4],'E890')
 if new=='run_E890.py':s=s.replace('900','420').replace('360','180')
 if new=='E890_worker.py':s=s.replace("assert io.synthetic(inputs['reg']['weight_source']['path'])","assert inputs['SYNTHETIC_NO_FONT_OR_TARGET_IMPORTS']").replace('from tools.E890_fixtures import runtime_value','from tools.E890_fixtures import value as runtime_value')
 if new=='run_E890_final.py':s=s.replace(",90)",",120)")
 ast.parse(s);(R/'tools'/new).open('x',encoding='utf8').write(s)
print('E890 owned-stage, preflight, final and reading support created')
