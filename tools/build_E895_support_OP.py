from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
for old in ['run_E886.py','run_E886_final.py','issue_E886_launch_permit.py','prepare_E886_reading.py','record_E886_reading.py']:
 new=old.replace('E886','E895');s=(R/'tools'/old).read_text(encoding='utf8').replace('E886','E895')
 if new=='run_E895.py':s=s.replace('180','300').replace('min(60,left)','min(120,left)')
 if new=='run_E895_final.py':s=s.replace(',60)',',90)')
 ast.parse(s);(R/'tools'/new).open('x',encoding='utf8').write(s)
for p in(R/'tools').glob('*E895*.py'):ast.parse(p.read_text(encoding='utf8'),filename=str(p))
print('E895 owned evaluator/release support prepared; no retained scores used')
