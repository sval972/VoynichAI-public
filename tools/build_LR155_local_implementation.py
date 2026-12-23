"""Own local implementation generator; never reads remote documentation."""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
for name in ['io','request','entity','entity_worker','preflight']:
 s=(R/f'tools/LR154_{name}.py').read_text(encoding='utf8').replace('LR154','LR155').replace('bounded botanical model metadata research','bounded pinned model documentation research')
 if name=='entity':s=s.replace('from tools.LR155_reference import EXPECTED,entity_ready','from tools.LR155_reference import EXPECTED,entity_ready')
 with (R/f'tools/LR155_{name}.py').open('x',encoding='utf8',newline='\n') as f:f.write(s)
for name in ['run_LR154_final','run_LR154_network_authorized']:
 s=(R/f'tools/{name}.py').read_text(encoding='utf8').replace('LR154','LR155').replace('repository/commit metadata GETs','pinned README/license GETs').replace('second conditional on root identity','second conditional on first verified blob').replace('no_model_code_weights_images_or_contact_authorized','no_model_execution_weights_images_or_contact_authorized')
 with (R/f'tools/{name.replace("LR154","LR155")}.py').open('x',encoding='utf8',newline='\n') as f:f.write(s)
