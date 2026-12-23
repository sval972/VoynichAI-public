from pathlib import Path
import sys,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
r=read('data/metadata/E965_preregistration.json')
for p,h in r['bindings'].items():assert sha(p)==h,p
names=['E964_io.py','E964_project_A.py','E964_project_B_v2.py','E964_claims_A.py','E964_claims_B.py','E964_claim_entry.py','E964_ledger_assembly.py','E964_worker.py','E964_driver.py','E964_control_worker.py','E964_clock.py','E964_qualification_helpers.py','build_E964_OP.py','final_E964.py','qualify_E964_v2.py','qualify_E964_outer.py','freeze_E964_v2.py','issue_E964_launch_permit.py','authorize_E964_call.py','prepare_E964_reading.py','record_E964_reading.py','close_E964_v2.py','prepare_E964_stage_manifest_OP.py']
reps=[('E964','E965'),('E965_project_B_v2','E965_project_B'),('UNIT_DEFINITION','GENERATOR_RULE'),('COMPLETE_RULE','INPUT_CONTRACT'),('SOURCE_ROLE','COMPLETE_STATISTIC'),('UNIT_RULES_DOCUMENTED_ONLY','GENERATOR_INPUT_DOCUMENTED_ONLY'),('UNIT_RULES_NOT_ESTABLISHED','GENERATOR_INPUT_NOT_ESTABLISHED'),('no_physical_unit_data_or_decoder_admission','no_generator_run_native_or_decoder_admission'),('Singulion','Ars'),('singulion','ars'),('Voynich','Combinatoria'),('voynich','combinatoria')]
for name in names:
 s=(R/'tools'/name).read_bytes().decode().replace('\r\n','\n')
 for old,new in reps:s=s.replace(old,new)
 target=name.replace('E964','E965')
 if target in ['E965_project_B_v2.py','qualify_E965_v2.py','freeze_E965_v2.py','close_E965_v2.py']:target=target.replace('_v2.py','.py')
 if name in ['E964_qualification_helpers.py','qualify_E964_v2.py']:
  s=s.replace(' UNIT',' GENERATOR').replace("'UNIT'","'GENERATOR'").replace(' RULE',' INPUT').replace("'RULE'","'INPUT'").replace(' SOURCE',' STATISTIC').replace("'SOURCE'","'STATISTIC'")
 if name=='qualify_E964_v2.py':
  s=s.replace("root=io.BASE+'/qualification/core_v2'","root=io.BASE+'/qualification/core'")
  s=s.replace("'x'*15990+' Ars'+' tail'","'x'*(16000-1-len('Ars'))+' Ars'+' tail'").replace("'x'*15990+' Ars'","'x'*(16000-1-len('Ars'))+' Ars'")
 if name=='freeze_E964_v2.py':
  s=s.replace('OP_E965_stage_preparation_v3','OP_E965_stage_preparation_v1').replace('OP_E965_qualification_v2','OP_E965_qualification_v1').replace('OP_E965_freeze_v2','OP_E965_freeze_v1')
 if name=='close_E964_v2.py':
  s=s.replace("('_v3'if suffix=='stage_preparation'else'_v2'if suffix in ['qualification','freeze']else'_v1')","'_v1'")
  s=s.replace('E965_UNIT_METHOD_READINESS_REPORT.md','E965_MATERIAL_GENERATOR_READINESS_REPORT.md').replace('unit_and_complete_rule_claim_presence','generator_and_input_claim_presence').replace('current_source_and_control_claim_presence','current_statistic_and_control_claim_presence')
  s=s.replace("'263 closed scopes'","'264 closed scopes'").replace("'264 closed scopes',1)","'265 closed scopes',1)").replace("'## Latest E963'","'## Latest E964'").replace("'## Prior E963'","'## Prior E964'")
  s=s.replace('one catalogue-grounded unit-method source window','one catalogue-grounded material-generator source window').replace('unit+rule','generator+input').replace('source+control','statistic+control').replace('no physical-unit/native/decoder admission','no generator/native/decoder execution').replace('264closed/19originalpartials','265closed/19originalpartials').replace('distinct unit-rule/control/semantic documentary gates','distinct generator-input/statistic-control/semantic documentary gates')
 ast.parse(s);(R/'tools'/target).open('xb').write(s.encode())
s=(R/'data/metadata/E964_capture_code.js.txt').read_bytes().decode().replace('E964','E965');a=s.index('const args=');b=s.index(';',a);s=s[:a]+'const args='+json.dumps(read('data/metadata/E965_tool_plan.json')['calls'][0],separators=(',',':'))+s[b:];(R/'data/metadata/E965_capture_code.js.txt').open('xb').write(s.encode())
write('data/metadata/E965_code_preparation.json',dict(utc=now(),templates={f'tools/{n}':sha(f'tools/{n}')for n in names},working_E964_scanner_B_v2_reused_new_scope_v1=True,all_originals_and_failures_preserved=True,new_generator_input_and_statistic_control_predicates=True,new_Ars_Combinatoria_literal_boundaries=True,cutoff_fixtures_recomputed_for_new_literal_lengths_before_qualification=True,new_code_LF_not_source_normalization=True,no_request_or_source_body=True));print('E965 working two-phase framework adapted to declared generator/input/statistic/control gates; no source request.')
