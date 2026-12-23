from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
for old,new in [('issue_E883_launch_permit.py','issue_E886_launch_permit.py'),('run_E883_final.py','run_E886_final.py'),('prepare_E885_reading.py','prepare_E886_reading.py'),('record_E885_reading.py','record_E886_reading.py')]:
 source=old[old.index('E'):old.index('E')+4];s=(R/'tools'/old).read_text(encoding='utf8').replace(source,'E886');ast.parse(s);(R/'tools'/new).open('x',encoding='utf8').write(s)
print('E886 frozen-release/final/reader support created')
