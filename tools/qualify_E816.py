"""Source-free finite qualification; actual checker functions, synthetic history."""
from pathlib import Path
import sys,json,hashlib,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E816_io as io,E816_contract as p,E816_reference as q
import tools.audit_E816 as audit
from PIL import Image
O=io.BASE+'/qualification';io.local(O).mkdir(parents=True,exist_ok=False);cases=[]
rows=[dict(PDF_page=i,path=f'results/E815/v1/render/pages/page-{i:03}.png',sha256='a'*64,pixels=[10,12]) for i in p.PAGES]
def compare(name,method,*args,valid=True):
    values=[]
    for module in [p,q]:
        try:values.append(getattr(module,method)(*args))
        except (ValueError,KeyError,TypeError,AssertionError):values.append('REJECT')
    assert values[0]==values[1],(name,values)
    assert (values[0] not in ['REJECT',False])==valid,(name,values)
    cases.append(name)
compare('selection-valid','selection',rows)
for k,v in [('PDF_page',True),('PDF_page',4),('path','outside.png'),('sha256','g'*64),('sha256','a'*63),('pixels',[True,12]),('pixels',[0,12]),('pixels',(10,12))]:
    x=copy.deepcopy(rows);x[0][k]=v;compare('selection-'+k+str(len(cases)),'selection',x,valid=False)
for x in [rows[::-1],rows[:-1],rows+[rows[0]],[rows[0]]*12,tuple(rows)]:compare('selection-shape'+str(len(cases)),'selection',x,valid=False)
intents=[dict(**r,utc=f'2026-01-01T00:00:{2*j:02}Z') for j,r in enumerate(rows)]
obs=[dict(**r,utc=f'2026-01-01T00:00:{2*j+1:02}Z',view_status='COMPLETE',prior_rendered_unviewed=True,section_id='FIXTURE_ONLY',printed_page_labels=[],visible_literals=[dict(text='Synthetic instruction',role='INSTRUCTION',confidence='HIGH'),dict(text='Synthetic example',role='WORKED_EXAMPLE',confidence='HIGH')],observations=[],inferences=[],unknowns=[]) for j,r in enumerate(rows)]
compare('annotation-valid','annotation',obs[0],rows[0]);compare('sequence-complete','sequence',rows,intents,obs,None)
for key,value in [('PDF_page',True),('path','other'),('view_status','GUESSED'),('prior_rendered_unviewed',False),('section_id',''),('observations','text'),('inferences',[0]),('unknowns',None),('visible_literals','x'),('visible_literals',[dict(text='x',role='x',confidence='CERTAIN')])]:
    x=copy.deepcopy(obs[0]);x[key]=value;compare('annotation-'+key,'annotation',x,rows[0],valid=False)
for status in ['PARTIAL','UNREADABLE','TRUNCATED']:
    x=copy.deepcopy(obs[:2]);x[-1]['view_status']=status;stop=dict(utc=x[-1]['utc'],last_PDF_page=6,reason='INCOMPLETE_NO_RETRY')
    compare('stop-'+status,'sequence',rows,intents[:2],x,stop)
    compare('missing-stop-'+status,'sequence',rows,intents[:2],x,None,valid=False)
compare('pending','sequence',rows,intents,obs[:-1],None,valid=False)
compare('unfinished','sequence',rows,intents[:2],obs[:2],None,valid=False)
x=copy.deepcopy(obs);x[1]['view_status']='TRUNCATED';compare('post-stop','sequence',rows,intents,x,None,valid=False)
x=copy.deepcopy(intents);x[2]['utc']='2025';compare('wrong-time','sequence',rows,x,obs,None,valid=False)
c=dict(section_id='FIXTURE_ONLY',input='a',operation='a maps to b',output='b',restrictions='fixture only',rule_refs=[dict(PDF_page=5,literal_index=0)],example_refs=[dict(PDF_page=5,literal_index=1)],complete_rule_high_attested=True,linked_example_high_attested=True)
compare('candidate-valid','readiness',obs,dict(candidate=c));compare('candidate-null','readiness',obs,dict(candidate=None))
for key,value in [('section_id','UNKNOWN'),('input',''),('operation',' '),('output',None),('restrictions',0),('rule_refs',[]),('example_refs',[]),('complete_rule_high_attested',False),('linked_example_high_attested',1),('rule_refs',[dict(PDF_page=True,literal_index=0)]),('rule_refs',[dict(PDF_page=4,literal_index=0)]),('rule_refs',[dict(PDF_page=5,literal_index=True)]),('rule_refs',[dict(PDF_page=5,literal_index=-1)]),('rule_refs',[dict(PDF_page=5,literal_index=1)])]:
    d=copy.deepcopy(c);d[key]=value;compare('candidate-'+key+str(len(cases)),'readiness',obs,dict(candidate=d),valid=False)
for mode in ['medium','cross-section','incomplete']:
    x=copy.deepcopy(obs)
    if mode=='medium':x[0]['visible_literals'][0]['confidence']='MEDIUM'
    elif mode=='cross-section':x[0]['section_id']='OTHER_COPY'
    else:x[0]['view_status']='TRUNCATED'
    compare(mode,'readiness',x,dict(candidate=c),valid=False)
processes=[]
for name,command,timeout,expected,timed in [('success',[io.BUNDLED,'-c','print("ok")'],10,0,False),('failure',[io.BUNDLED,'-c','raise SystemExit(7)'],10,7,False),('timeout',[io.BUNDLED,'-c','import time;time.sleep(30)'],.2,None,True)]:
    x=io.owned(command,O+'/'+name,timeout);io.write(O+'/'+name+'_supervisor.json',x);assert x['child_ended'] and x['timeout']==timed and (expected is None or x['returncode']==expected);assert all(x[k+'_raw']['bytes']<8192 for k in ['stdout','stderr']);processes.append(name)
try:io.owned([io.BUNDLED,'-c','raise SystemExit(99)'],O+'/success',1)
except AssertionError:cases.append('exclusive-before-launch')
else:raise AssertionError('duplicate child')

saved=audit.R;stages=[]
for mode in ['complete','candidate','stopped','corrupt-PNG','wrong-dimensions','pending','post-stop','premature','missing-stop','cross-section','medium']:
    root=io.local(O+'/stage_'+mode);root.mkdir();audit.R=root
    def put(path,x):
        t=root/path;t.parent.mkdir(parents=True,exist_ok=True);t.write_text(json.dumps(x),encoding='utf8')
    source=root/'fixture.bin';source.write_bytes(b'source-free');images=[]
    for i in p.PAGES:
        path=f'results/E815/v1/render/pages/page-{i:03}.png';t=root/path;t.parent.mkdir(parents=True,exist_ok=True);Image.new('RGB',(10,11) if mode=='wrong-dimensions' and i==5 else (10,12),'white').save(t)
        if mode=='corrupt-PNG' and i==5:t.write_bytes(b'notPNG')
        images.append(dict(PDF_page=i,path=path,sha256=hashlib.sha256(t.read_bytes()).hexdigest(),pixels=[10,12]))
    put('results/E815/v1/pre_view_audit.json',dict(ready=True,pages=images))
    put('results/E815/v1/independent_audit.json',dict(P0='PASS_SCOPED_PROVENANCE',P2='PARTIAL',pages_viewed=[1,2,3,4],unviewed_pages=p.PAGES))
    put('results/E815/report_artifact_manifest.json',dict(hashes={r['path']:r['sha256'] for r in images}))
    paths=['results/E815/v1/pre_view_audit.json','results/E815/v1/independent_audit.json','results/E815/report_artifact_manifest.json']
    put('logs/source_history_lookups/E816_manual_history_v1.json',dict(evidence_hashes={x:hashlib.sha256((root/x).read_bytes()).hexdigest() for x in paths}))
    put('data/metadata/E816_preregistration.json',dict(images=images,source_path='fixture.bin',source_bytes=11,source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),bindings={}))
    put('data/metadata/E816_code_freeze.json',dict(bindings={},runtime_files=[]));(root/io.BASE).mkdir(parents=True)
    audit.pre_view();a=json.loads((root/io.BASE/'pre_view_audit.json').read_text(encoding='utf8'))
    assert a['ready']==(mode not in ['corrupt-PNG','wrong-dimensions'])
    s=dict(child_ended=True,returncode=0,timeout=False,child_pid=100,parent_pid=99,utc=a['utc'])
    for label in ['stdout','stderr']:
        path=io.BASE+'/pre_view_'+label+'.bin';(root/path).write_bytes(b'');s[label+'_raw']=dict(path=path,sha256=hashlib.sha256(b'').hexdigest())
    put(io.BASE+'/pre_view_supervisor.json',s);put(io.BASE+'/pre_view_launch.json',dict(child_pid=100,parent_pid=99,utc=a['utc']))
    for tag in ['E816_qualification_v1','E816_freeze_v1','OP_E816_pre_view_v1']:
        put('logs/storage_resume_2026_10_03/'+tag+'_guard.json',dict(worker_pid=99,worker_returncode=0,stop_reason=None,storage_events=[],finished_utc=a['utc'],SYNTHETIC=True));(root/'logs/storage_resume_2026_10_03'/str(tag+'.log')).write_text('SYNTHETIC',encoding='utf8')
    count=0 if not a['ready'] or mode=='premature' else 2 if mode in ['stopped','missing-stop'] else 12
    for j,r in enumerate(images[:count]):
        v=dict(**r,utc=a['utc']);put(io.BASE+f'/observations/{r["PDF_page"]:02}_view_intent.json',v)
        if mode=='pending' and j==11:continue
        o=copy.deepcopy(obs[j]);o.update(v);o.update(single_view_attested=True,tool='view_image original')
        if mode in ['stopped','post-stop','missing-stop'] and j==1:o['view_status']='TRUNCATED'
        if mode=='cross-section' and j==0:o['section_id']='OTHER_COPY'
        if mode=='medium' and j==0:o['visible_literals'][0]['confidence']='MEDIUM'
        put(io.BASE+f'/observations/{r["PDF_page"]:02}_observation.json',o)
    if mode=='stopped':put(io.BASE+'/observations/stop.json',dict(utc=a['utc'],last_PDF_page=6,reason='INCOMPLETE_NO_RETRY'))
    if a['ready']:
        candidate=c if mode in ['candidate','cross-section','medium'] else None
        put(io.BASE+'/observations/readiness_decision.json',dict(utc=a['utc'],candidate=candidate,P1='CANDIDATE_FOR_SEPARATE_EXECUTABLE_TEST' if candidate else 'NOT_READY',P2='PARTIAL' if mode in ['stopped','missing-stop'] else 'FIXED_WINDOW_READING_ONLY',P3='FULL_ENCODER_NOT_READY'))
    success=mode in ['complete','candidate','stopped','corrupt-PNG','wrong-dimensions']
    try:audit.final()
    except (ValueError,AssertionError,FileNotFoundError):assert not success,mode
    else:assert success,mode
    stages.append(dict(mode=mode,expected_final_acceptance=success,actual_checker_functions=True,synthetic_guards_views_history=True,no_actual_source_or_display=True))
audit.R=saved
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',case_count=len(cases),cases=cases,stage_cases=stages,owned_process_cases=processes,no_source_body_or_actual_image_views=True))
print(json.dumps(dict(status='PASS',checks=len(cases),stage_cases=len(stages),real_owned_process_cases=len(processes))))
