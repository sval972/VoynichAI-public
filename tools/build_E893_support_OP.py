from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
names=['E892_worker.py','E892_preflight.py','run_E892.py','run_E892_final.py','issue_E892_launch_permit.py','prepare_E892_reading.py','record_E892_reading.py']
for old in names:
 new=old.replace('E892','E893');s=(R/'tools'/old).read_text(encoding='utf8').replace('E892','E893')
 if new=='run_E893.py':s=s.replace('420','1320').replace('min(180,left)','min(600,left)').replace('forward_control_images_native_or_holdout_use=0','native_or_holdout_use=0')
 if new=='run_E893_final.py':s=s.replace(',120)',',180)')
 ast.parse(s);(R/'tools'/new).open('x',encoding='utf8').write(s)
print('E893 fixed owned-stage/release support prepared before qualification and actual control use')
