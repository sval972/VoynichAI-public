from pathlib import Path
import sys,json,copy,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E812_contract as p,E812_reference as q,E812_io as io
import tools.audit_E812 as audit
from PIL import Image
O=io.BASE+'/qualification';io.local(O).mkdir(parents=True,exist_ok=False);cases=[]
r=dict(PDF_page=13,path='results/E807/v1/render/pages/page-13.png',sha256='a'*64,pixels=[96,128])
figures=[dict(slot=i+1,vowel=p.VOWELS[i],side=p.SIDES[i],level=p.LEVELS[i],label='fixture'+str(i),confidence='HIGH',whole_complete=True,whole=[1,1+20*i,90,19+20*i],body_hint=[10,4+20*i,40,16+20*i],affix_hint=[35,8+20*i,50,12+20*i],unknowns=[]) for i in range(6)]
base=dict(**r,view_status='COMPLETE',repeated_known_development=True,figures=figures,observations=[],inferences=[],unknowns=[])
def check(name,method,*args,expected=True):
    a=getattr(p,method)(*args);b=getattr(q,method)(*args);assert a==b==expected,(name,a,b,expected);cases.append(name)
check('selection','selection',r)
for key,value in [('PDF_page',True),('PDF_page',14),('path','other'),('sha256','z'*64),('pixels',[True,128])]:
    x=dict(r);x[key]=value;check('selection-'+key+str(value),'selection',x,expected=False)
check('annotation-overlap-valid','annotation',base,r);check('ready','readiness',base,r,expected='SOURCE_ROLE_HINTS_ONLY')
for b in [[0,0,96,128],[1,2,3,4]]:check('rect-valid'+str(b),'rectangle',b,r['pixels'])
for b in [[True,0,2,2],[-1,0,2,2],[0,-1,2,2],[0,0,97,2],[0,0,2,129],[4,2,3,4],[1,4,3,2],[1,2,1,4],None,(0,0,2,2),[0,0,2]]:check('rect-invalid'+str(b),'rectangle',b,r['pixels'],expected=False)
for key,value in [('slot',True),('slot',2),('vowel','o'),('side','right'),('level','upper'),('label',''),('confidence','CERTAIN'),('whole_complete','yes'),('whole',[0,0,97,20]),('body_hint',[0,0,2,2]),('affix_hint',[-1,0,2,2]),('unknowns','text')]:
    x=copy.deepcopy(base);x['figures'][0][key]=value;check('figure-'+key,'annotation',x,r,expected=False)
for xs in [figures[:-1],figures[::-1],[figures[0]]*6]:
    x=copy.deepcopy(base);x['figures']=xs;check('figure-structure'+str(len(cases)),'annotation',x,r,expected=False)
for key,value in [('view_status','GUESSED'),('repeated_known_development',False),('observations','x'),('inferences',[0]),('unknowns',None),('figures','x')]:
    x=copy.deepcopy(base);x[key]=value;check('record-'+key,'annotation',x,r,expected=False)
for key,value in [('confidence','LOW'),('whole_complete',False),('body_hint',None)]:
    x=copy.deepcopy(base);x['figures'][0][key]=value
    if value is None:x['figures'][0]['confidence']='UNKNOWN'
    check('partial-'+key,'readiness',x,r,expected='PARTIAL')
for status in ['PARTIAL','UNREADABLE','TRUNCATED']:
    x=copy.deepcopy(base);x['figures']=[];x['view_status']=status;check('technical-'+status,'readiness',x,r,expected='PARTIAL')
children=[]
for name,command,timeout,code,timed in [('success',[io.BUNDLED,'-c','print("ok")'],10,0,False),('failure',[io.BUNDLED,'-c','raise SystemExit(7)'],10,7,False),('timeout',[io.BUNDLED,'-c','import time;time.sleep(30)'],.2,None,True)]:
    x=io.owned(command,O+'/'+name,timeout);io.write(O+'/'+name+'_supervisor.json',x);assert x['child_ended'] and x['timeout']==timed and (code is None or x['returncode']==code);children.append(name)
saved=audit.R;stages=[]
for mode in ['complete','technical_partial','uncertain_roles','pending','extra_intent']:
    root=io.local(O+'/stage_'+mode);root.mkdir();audit.R=root
    def put(path,x):
        t=root/path;t.parent.mkdir(parents=True,exist_ok=True);t.write_text(json.dumps(x))
    source=root/'fixture.bin';source.write_bytes(b'source-free');h=hashlib.sha256(b'source-free').hexdigest()
    image=root/r['path'];image.parent.mkdir(parents=True);Image.new('RGB',(96,128),'white').save(image);row={**r,'sha256':hashlib.sha256(image.read_bytes()).hexdigest()}
    put('data/metadata/E812_preregistration.json',dict(image=row,source_path='fixture.bin',bindings={'fixture.bin':h}));put('data/metadata/E812_code_freeze.json',dict(bindings={},runtime_files=[]))
    put('results/E807/v1/pre_view_audit.json',dict(ready=True,pages=[row]));put('results/E807/v1/observations/13_observation.json',dict(**row,view_status='COMPLETE'));(root/io.BASE).mkdir(parents=True);audit.pre_view();a=json.loads((root/io.BASE/'pre_view_audit.json').read_text());utc=a['utc']
    s=dict(child_ended=True,returncode=0,timeout=False,child_pid=100,parent_pid=99,utc=utc)
    for k in ['stdout','stderr']:
        path=io.BASE+'/pre_view_'+k+'.bin';(root/path).write_bytes(b'');s[k+'_raw']=dict(path=path,sha256=hashlib.sha256(b'').hexdigest())
    put(io.BASE+'/pre_view_supervisor.json',s);put(io.BASE+'/pre_view_launch.json',dict(child_pid=100,parent_pid=99,utc=utc))
    for tag in ['E812_qualification_v1','E812_freeze_v1','OP_E812_pre_view_v1']:
        put('logs/storage_resume_2026_10_03/'+tag+'_guard.json',dict(worker_pid=99,worker_returncode=0,stop_reason=None,storage_events=[],finished_utc=utc,SYNTHETIC=True));(root/'logs/storage_resume_2026_10_03'/str(tag+'.log')).write_text('SYNTHETIC')
    put(io.BASE+'/observations/13_view_intent.json',dict(**row,utc=utc))
    o=copy.deepcopy(base);o.update(row);o.update(utc=utc,single_view_attested=True,tool='view_image original',SYNTHETIC=True)
    if mode=='technical_partial':o.update(view_status='TRUNCATED',figures=[]);put(io.BASE+'/observations/stop.json',dict(utc=utc,reason='INCOMPLETE_NO_RETRY',last_PDF_page=13))
    if mode=='uncertain_roles':o['figures'][0].update(confidence='UNKNOWN',body_hint=None)
    if mode!='pending':put(io.BASE+'/observations/13_observation.json',o)
    if mode=='extra_intent':put(io.BASE+'/observations/14_view_intent.json',dict(**row,utc=utc))
    put(io.BASE+'/observations/role_decision.json',dict(utc=utc,P1='PARTIAL' if mode in ['technical_partial','uncertain_roles'] else 'SOURCE_ROLE_HINTS_ONLY',numerical_measurement_run=False))
    try:audit.final()
    except AssertionError:assert mode in ['pending','extra_intent']
    else:assert mode not in ['pending','extra_intent']
    stages.append(dict(mode=mode,actual_checker_functions=True,synthetic_orchestration_no_source_views=True))
audit.R=saved
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',case_count=len(cases),cases=cases,stage_cases=stages,owned_process_cases=children,no_source_image_views=True))
print(json.dumps(dict(status='PASS',checks=len(cases),stage_cases=len(stages),owned_process_cases=len(children))))
