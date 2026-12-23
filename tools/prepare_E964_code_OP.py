from pathlib import Path
import sys,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
r=read('data/metadata/E964_preregistration.json')
for p,h in r['bindings'].items():assert sha(p)==h,p
names=['E957_io.py','E957_project_A.py','E957_project_B.py','E957_claim_entry.py','E957_worker.py','E957_driver.py','build_E957_OP.py','final_E957.py','issue_E957_launch_permit.py','prepare_E957_reading.py','record_E957_reading.py','E957_control_worker.py','prepare_E957_stage_manifest_OP.py']
for name in names:
 s=(R/'tools'/name).read_bytes().decode().replace('E957','E964').replace('secondary_TRAIN_prediction_pass','secondary_control_prediction_pass')
 if name=='E957_project_A.py':
  start=s.index('    patterns=');end=s.index('\n    occurrences=',start);s=s[:start]+"    patterns=[re.compile(r'(?<![A-Za-z0-9_])singulion(?![A-Za-z0-9_])'),re.compile(r'(?<![A-Za-z0-9_])voynich(?![A-Za-z0-9_])')]"+s[end:]
 if name=='E957_project_B.py':
  s=s.replace("[['horae-lsv2','horae_lsv2'],['10.5281/zenodo.16919911']]","[['singulion'],['voynich']]")
  s=s.replace("if group==0 and window[end]in wordchars:continue\n     if group==1 and not(window[end].isspace()or window[end]in ends):continue","if window[end]in wordchars:continue")
 ast.parse(s);(R/'tools'/name.replace('E957','E964')).open('xb').write(s.encode())
s=(R/'tools/E962_ledger_assembly.py').read_bytes();(R/'tools/E964_ledger_assembly.py').open('xb').write(s)
for name in ['E963_clock.py','authorize_E963_call.py']:
 s=(R/'tools'/name).read_bytes().decode().replace('E963','E964');(R/'tools'/name.replace('E963','E964')).open('xb').write(s.encode())
s=(R/'data/metadata/E957_capture_code.js.txt').read_bytes().decode().replace('E957','E964');a=s.index('const args=');b=s.index(';',a);s=s[:a]+'const args='+json.dumps(read('data/metadata/E964_tool_plan.json')['calls'][0],separators=(',',':'))+s[b:];(R/'data/metadata/E964_capture_code.js.txt').open('xb').write(s.encode())
write('data/metadata/E964_code_preparation.json',dict(utc=now(),new_unit_method_and_control_semantic_claim_gates=True,new_necessary_identity_literals_not_authentication=True,preserved_two_phase_immutable_config_framework=True,template_bindings={'tools/'+n:sha('tools/'+n)for n in names+['E962_ledger_assembly.py','E963_clock.py','authorize_E963_call.py']},no_open_or_source_body=True));print('E964 two-phase source-window framework and unit-method gates prepared; no request.')
