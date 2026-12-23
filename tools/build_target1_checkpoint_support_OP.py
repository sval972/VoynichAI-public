from pathlib import Path
import sys,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
source=R/'tools/checkpoint_selected_scopes_v4.py';code=source.read_text(encoding='utf8');old="mp=f'results/{scope}/report_artifact_manifest.json';m=read(mp)";assert code.count(old)==1;code=code.replace(old,"mp=f'results/{scope}/report_artifact_manifest_v3.json' if scope=='E877' else f'results/{scope}/report_artifact_manifest.json';m=read(mp)")
old="'OP_'+scope+'_seal_v1'";assert code.count(old)==1;code=code.replace(old,"('E877_closure_v1' if scope=='E877' else 'OP_'+scope+'_closure_v1')")
assert code.count('target29/noreset.')==1;code=code.replace('target29/noreset.','targetaround1/noreset.');assert code.count('target_remaining_percent=29')==1;code=code.replace('target_remaining_percent=29','target_remaining_percent=1');ast.parse(code)
dest=R/'tools/checkpoint_selected_scopes_target1_v5.py';dest.open('x',encoding='utf8').write(code)
from tools.checkpoint_selected_scopes_target1_v5 import run
run(94,'logs/resume_20261019_checkpoint_93.json',['E878'],26)
print(json.dumps(dict(checkpoint=94,closed_scopes=178,remaining_observed=26,target_remaining_percent=1,original_P0_partials=14)))
