from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E967_io as io
r=io.read(io.REG)
for p,h in r['bindings'].items():assert io.sha(p)==h,p
for name in ['E966_driver.py','E966_actual_driver_entry.py','final_E966.py','issue_E966_launch_permit.py']:
 s=(R/'tools'/name).read_bytes().decode().replace('\r\n','\n').replace('E966','E967')
 if name=='E966_driver.py':
  old="if projection is not None:assert values[0]['status']=='COMPLETE';pred=projection['prediction_pass'];P1='CALIBRATION_LABEL_LEAD_ONLY'if pred else'NO_EXPLICIT_CALIBRATION_LABEL_IN_RETAINED_METADATA'";assert old in s;s=s.replace(old,"if projection is not None:assert values[0]['status']=='COMPLETE';pred=projection['prediction_pass'];P1=projection['P1']")
  s=s.replace("bindings={source:before};bindings.update", "bindings={source:before};bindings.update({p.relative_to(R).as_posix():io.sha(p.relative_to(R))for p in io.local(source).parent.iterdir()if p.is_file()});bindings.update")
 if name=='E966_actual_driver_entry.py':s=s.replace('io.permit();c=','io.permit();io.guard(\'OP_E967_build_v1\');c=')
 ast.parse(s);(R/'tools'/name.replace('E966','E967')).open('xb').write(s.encode())
s=(R/'tools/build_E962_OP.py').read_bytes().decode().replace('\r\n','\n').replace('E962','E967');ast.parse(s);(R/'tools/build_E967_OP.py').open('xb').write(s.encode())
for p in(R/'tools').glob('*E967*.py'):ast.parse(p.read_bytes().decode())
for p in ['raw','run','independent_audit.json','tool_intent.json']:assert not io.local(io.BASE+'/'+p).exists()
io.write('data/metadata/E967_code_preparation.json',dict(utc=io.now(),new_HEAD_client_no_body_read=True,separate_regex_manual_Location_interpreters=True,shared_packet_hash_schema_assumption_explicit=True,original_source_and_scope_failures_unchanged=True,templates={p:io.sha(p)for p in ['tools/E966_driver.py','tools/E966_actual_driver_entry.py','tools/final_E966.py','tools/issue_E966_launch_permit.py','tools/build_E962_OP.py']},no_request=True));print('E967 HEAD-client/packet/location framework prepared, no source operation.')
