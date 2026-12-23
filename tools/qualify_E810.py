from pathlib import Path
import sys,copy,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E810_io as io,E810_contract as p,E810_reference as q
import tools.audit_E810 as audit
from PIL import Image
O=io.BASE+'/qualification';io.local(O).mkdir(parents=True,exist_ok=False);cases=[]
rows=[dict(PDF_page=i,path=f'results/E807/v1/render/pages/page-{i:02}.png',sha256='a'*64,pixels=[10,12]) for i in p.PAGES]

def compare(name,method,*args,valid=True):
    values=[]
    for module in [p,q]:
        try:values.append(getattr(module,method)(*args))
        except (ValueError,KeyError,TypeError):values.append('REJECT')
    assert values[0]==values[1],(name,values)
    assert (values[0] not in ['REJECT',False])==valid,(name,values)
    cases.append(name)

compare('selection-valid','selection',rows)
for key,value in [('PDF_page',True),('PDF_page',10),('path','other.png'),('sha256','g'*64),('sha256','a'*63),('pixels',[True,12]),('pixels',[0,12]),('pixels',(10,12))]:
    x=copy.deepcopy(rows);x[0][key]=value;compare('selection-'+str(len(cases)),'selection',x,valid=False)
for x in [rows[::-1],rows[:-1],rows+[rows[0]],[rows[0]]*5,tuple(rows)]:compare('selection-structure-'+str(len(cases)),'selection',x,valid=False)
intents=[dict(**r,utc=f'2026-01-01T00:00:{2*j:02}Z') for j,r in enumerate(rows)]
obs=[dict(**r,utc=f'2026-01-01T00:00:{2*j+1:02}Z',view_status='COMPLETE',repeated_known_development=True,transcriptions=[dict(subject='fixture',text='synthetic',confidence='HIGH')],observations=[],inferences=[],unknowns=[]) for j,r in enumerate(rows)]
compare('annotation-valid','annotation',obs[0],rows[0]);compare('sequence-valid','sequence',rows,intents,obs,None)
for key,value in [('path','other'),('view_status','GUESSED'),('repeated_known_development',False),('observations','text'),('inferences',[0]),('unknowns',None),('transcriptions','x'),('transcriptions',[dict(subject='x',text='x',confidence='CERTAIN')]),('transcriptions',[dict(subject='',text='x',confidence='HIGH')])]:
    o=copy.deepcopy(obs[0]);o[key]=value;compare('annotation-'+key,'annotation',o,rows[0],valid=False)
for status in ['PARTIAL','UNREADABLE','TRUNCATED']:
    o=copy.deepcopy(obs[:2]);o[-1]['view_status']=status;stop=dict(utc=o[-1]['utc'],last_PDF_page=12,reason='INCOMPLETE_NO_RETRY')
    compare('stopped-'+status,'sequence',rows,intents[:2],o,stop)
    compare('missing-stop-'+status,'sequence',rows,intents[:2],o,None,valid=False)
compare('pending-intent','sequence',rows,intents,obs[:-1],None,valid=False)
compare('unfinished-complete','sequence',rows,intents[:2],obs[:2],None,valid=False)
x=copy.deepcopy(obs);x[1]['view_status']='TRUNCATED';compare('later-after-stop','sequence',rows,intents,x,None,valid=False)
x=copy.deepcopy(intents);x[2]['utc']='2025';compare('wrong-time','sequence',rows,x,obs,None,valid=False)
x=copy.deepcopy(intents);x[2]['PDF_page']=15;compare('wrong-page-order','sequence',rows,x,obs,None,valid=False)
processes=[]
for name,command,timeout,expected,timed in [('success',[io.BUNDLED,'-c','print("ok")'],10,0,False),('failure',[io.BUNDLED,'-c','raise SystemExit(7)'],10,7,False),('timeout',[io.BUNDLED,'-c','import time;time.sleep(30)'],.2,None,True)]:
    x=io.owned(command,O+'/'+name,timeout);io.write(O+'/'+name+'_supervisor.json',x);assert x['child_ended'] and x['timeout']==timed and (expected is None or x['returncode']==expected);assert all(x[k+'_raw']['bytes']<8192 for k in ['stdout','stderr']);processes.append(name)
try:io.owned([io.BUNDLED,'-c','raise SystemExit(99)'],O+'/success',1)
except AssertionError:cases.append('owned-exclusive-before-launch')
else:raise AssertionError('duplicate child')

# Actual checker functions on source-free fixtures; orchestration records synthetic.
saved=audit.R;stage=[]
for mode in ['complete','stopped','pending','post-stop']:
    root=io.local(O+'/stage_'+mode);root.mkdir();audit.R=root
    def put(path,x):
        t=root/path;t.parent.mkdir(parents=True,exist_ok=True);t.write_text(json.dumps(x))
    source=root/'fixture.bin';source.write_bytes(b'source-free');h=hashlib.sha256(b'source-free').hexdigest();images=[]
    for i in p.PAGES:
        path=f'results/E807/v1/render/pages/page-{i:02}.png';t=root/path;t.parent.mkdir(parents=True,exist_ok=True);Image.new('RGB',(10,12),'white').save(t)
        r=dict(PDF_page=i,path=path,sha256=hashlib.sha256(t.read_bytes()).hexdigest(),pixels=[10,12]);images.append(r);put(f'results/E807/v1/observations/{i:02}_observation.json',dict(**r,view_status='COMPLETE'))
    put('data/metadata/E810_preregistration.json',dict(images=images,source_path='fixture.bin',source_sha256=h,bindings={}))
    put('data/metadata/E810_code_freeze.json',dict(bindings={},runtime_files=[]));put('results/E807/v1/pre_view_audit.json',dict(ready=True,pages=images))
    put('results/E807/v1/independent_audit.json',dict(P0='PASS_SCOPED_PROVENANCE',P1='PRIOR_PRINTED_IDENTITY_RETAINED',source_sha256=h))
    (root/io.BASE).mkdir(parents=True);audit.pre_view();a=json.loads((root/io.BASE/'pre_view_audit.json').read_text())
    rawhash=hashlib.sha256(b'').hexdigest();s=dict(child_ended=True,returncode=0,timeout=False,child_pid=100,parent_pid=99,utc=a['utc'])
    for label in ['stdout','stderr']:
        path=io.BASE+'/pre_view_'+label+'.bin';(root/path).write_bytes(b'');s[label+'_raw']=dict(path=path,sha256=rawhash)
    put(io.BASE+'/pre_view_supervisor.json',s);put(io.BASE+'/pre_view_launch.json',dict(child_pid=100,parent_pid=99,utc=a['utc']))
    for tag in ['E810_qualification_v1','E810_freeze_v1','OP_E810_pre_view_v1']:
        put('logs/storage_resume_2026_10_03/'+tag+'_guard.json',dict(worker_pid=99,worker_returncode=0,stop_reason=None,storage_events=[],finished_utc=a['utc'],SYNTHETIC=True));(root/'logs/storage_resume_2026_10_03'/str(tag+'.log')).write_text('SYNTHETIC')
    count=2 if mode=='stopped' else 5
    for j,r in enumerate(images[:count]):
        v=dict(**r,utc=a['utc']);put(io.BASE+f'/observations/{r["PDF_page"]:02}_view_intent.json',v)
        if mode=='pending' and j==4:continue
        o=dict(**v,view_status='TRUNCATED' if (mode=='stopped' and j==1) or (mode=='post-stop' and j==1) else 'COMPLETE',repeated_known_development=True,single_view_attested=True,tool='view_image original',transcriptions=[],observations=[],inferences=[],unknowns=[]);put(io.BASE+f'/observations/{r["PDF_page"]:02}_observation.json',o)
    if mode=='stopped':put(io.BASE+'/observations/stop.json',dict(utc=a['utc'],last_PDF_page=12,reason='INCOMPLETE_NO_RETRY'))
    put(io.BASE+'/observations/transcription_decision.json',dict(utc=a['utc'],P2='PARTIAL' if mode=='stopped' else 'TRANSCRIPTION_PREPARATION_ONLY',two_independent_derivations_run=False))
    try:audit.final()
    except (ValueError,AssertionError):assert mode in ['pending','post-stop']
    else:assert mode in ['complete','stopped']
    stage.append(dict(mode=mode,actual_checker_functions=True,synthetic_orchestration_no_source_or_actual_view=True))
audit.R=saved
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',cases=cases,case_count=len(cases),stage_cases=stage,owned_process_cases=processes,no_source_body_or_actual_image_views=True))
print(json.dumps(dict(status='PASS',checks=len(cases),stage_cases=len(stage),owned_process_cases=len(processes))))
