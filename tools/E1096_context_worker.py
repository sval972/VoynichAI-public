from pathlib import Path
import sys,os,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1096_io as io
from tools.E1096_runtime import Trace,gate,ROLES
from tools.E1096_controls import NAMES,altered
from tools.E1096_callbacks import run as callback
role=sys.argv[1];assert len(sys.argv)==2 and role in ROLES
entry=Trace();assert io.verify(io.FREEZE,entry)
launch=io.read(io.BASE+'/launch_permit.json');lg=io.guard('OP_E1096_launch_gate_v1');assert launch['creator_pid']==lg['worker_pid'] and launch['freeze_SHA256']==io.sha(io.FREEZE)
master=io.read(io.PROFILE)['profile'];folder=io.BASE+'/contexts/'+role;io.local(folder).mkdir(parents=True,exist_ok=False)
io.write(folder+'/worker_intent.json',dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getppid(),role=role,execution_context=ROLES[role],freeze_SHA256=io.sha(io.FREEZE),stage_profile_SHA256=io.sha(io.PROFILE)))
entries=[]
def positive():entries.append('positive');return callback(role,folder+'/positive_callback')
results=[dict(name='positive',**gate(master,role,ROLES[role],positive))]
for name in NAMES:
    cap,stage,context=altered(master,name,role)
    def negative(name=name):entries.append(name);return dict(unexpected_callback=name)
    results.append(dict(name=name,input_capsule=cap,requested_stage=stage,requested_context=context,**gate(master,stage,context,negative,cap=cap)))
positive_pass=results[0]['gate_pass'] is True
negative_pass=all(r['gate_pass'] is False and r['callback_entries']==r['filesystem_open_entries']==0 and r['forbidden_preopen_refusals']==(1 if r['name']=='forbidden_path' else 0) for r in results[1:])
trace_safe=all(not(any(v['kind']=='FILE_OPEN' and ('/envs/e1056_pdf2/' in v['path'].lower() or v['path'].lower().endswith('/pymupdf.exe')) for v in r['selected_file_trace'])) for r in results)
pdf_modules=[n for n in sys.modules if n=='fitz' or n.startswith(('fitz.','pymupdf','pypdf'))]
answer=True if positive_pass and negative_pass and trace_safe and not pdf_modules and entries==['positive'] else False if results[0]['input_capsule_accepted'] and results[0]['runtime_check_complete'] else None
result=dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getppid(),role=role,execution_context=ROLES[role],interpreter=sys.executable.replace('\\','/'),complete=True,forecast_pass=answer,entry_binding_trace=entry.events,controls=results,controlled_callback_names=entries,PDF_modules_loaded=pdf_modules,real_source_GETs=0,stage_profile_SHA256=io.sha(io.PROFILE),freeze_SHA256=io.sha(io.FREEZE))
io.write(folder+'/result.json',result);assert io.read(folder+'/result.json')==result
io.write(folder+'/worker_terminal.json',dict(utc=io.now(),pid=os.getpid(),role=role,normal_worker_end=True,result_SHA256=io.sha(folder+'/result.json')))
print('E1096',role,'complete owned stage controls; source GETs0/PDF0, result preserved.')
