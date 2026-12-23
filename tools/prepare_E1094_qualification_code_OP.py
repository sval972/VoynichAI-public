from pathlib import Path
import ast
R=Path(__file__).resolve().parents[1]
t=(R/'tools/qualify_E1083_v2.py').read_text().replace('E1083','E1094')
start=t.index('from tools.E1094_lifecycle import record');end=t.index('paths=[p.relative_to',start)
replacement='''from tools.E1094_assessment_qualification import run as assessment_controls
def add(value):
 global checks
 assert value;checks+=1
assessment_controls(add)
for role in ['A','B']:
 for fault in ['binding_mutation','wrong_runtime_context','runtime_hash_mutation','runtime_dependency_missing']:
  qroot=root+'/gate_'+role+'_'+fault;pr=bind(qroot,dict(owned='GATE CHECK'));cp=qroot+'/config.json';io.write(cp,dict(problem=pr,faults={role:fault}));a=run(cp,qroot+'/run',True)
  add(a['P0']!='PASS_SCOPED_PROVENANCE' and a['all_owned_children_ended'])
  r=io.read(next(x['result'] for x in a['actors'] if x['role']==role));add(r['runtime_gate_pass'] is False and type(r['reader_callback_entries']) is int and r['reader_callback_entries']==0)
from tools.E1094_lifecycle import exact_return
owned=b'OWNED COMPLETE ASCII\\n'
for r,want in [(dict(exit_code=0,output=owned.decode()),True),(dict(exit_code=True,output=owned.decode()),False),(dict(exit_code=1,output=owned.decode()),False),(dict(exit_code=0,output=owned.decode()[:-1]),False),(dict(exit_code=0,output=owned.decode(),session_id=1),False)]:
 try:got=exact_return(r,owned)
 except Exception:got=False
 add(got is want)
'''
t=t[:start]+replacement+t[end:];ast.parse(t);(R/'tools/qualify_E1094_OP.py').open('x',encoding='utf8').write(t)
base="from pathlib import Path\nimport sys\nsys.path.insert(0,str(Path(__file__).resolve().parents[1]))\n"
for name,module,call in [('freeze_E1094','lifecycle','freeze'),('issue_E1094_launch','lifecycle','launch'),('authorize_E1094_call','capture','authorize'),('verify_E1094_capture_ready_OP','capture','ready'),('receipt_E1094_capture_OP','capture','receipt'),('run_E1094_final_OP','lifecycle','actual'),('prepare_E1094_reading','lifecycle','prepare'),('record_E1094_reading','lifecycle','record')]:
    text=base+'from tools.E1094_'+module+' import '+call+'\n'+call+'()\n';ast.parse(text);(R/('tools/'+name+'.py')).open('x',encoding='utf8').write(text)
print('E1094 new complete encoder/gate/HTTP+HTTPS/name/receipt qualification and fixed phase wrappers ready; no runs/source.')
