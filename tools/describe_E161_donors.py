from pathlib import Path
import sys,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,load
from src.imaging.qualified_lines import ctc_minimum_steps
from src.imaging.line_ctc_control import encode
O=Path('results/E161/v1');pre=load(O/'preflight.json');rows={z['key']:z for z in load(O/'training_manifest.json')};checks=[]
for key,donor in pre['cyclic_donors'].items():
 q=rows[key];v=rows[donor];checks.append(dict(key=key,donor=donor,T=q['T'],donor_minimum_steps=ctc_minimum_steps(encode(v['target_codepoints'])),exact_target_duplicate=q['target_codepoints']==v['target_codepoints']))
assert all(z['T']>=z['donor_minimum_steps'] for z in checks);dump(O/'donor_feasibility_descriptive.json',dict(scope='postfit reconstruction of the registered pretraining feasibility check',pairs=checks,identical_target_pairs=sum(z['exact_target_duplicate'] for z in checks)))
print('Verified92cyclic donor pairs; identical targets',sum(z['exact_target_duplicate'] for z in checks))
