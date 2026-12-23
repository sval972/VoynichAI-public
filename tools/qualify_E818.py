"""Source-free table/record qualification with actual checker-function fixtures."""
from pathlib import Path
import sys,json,hashlib,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E818_io as io,E818_contract as p,E818_reference as q
import tools.audit_E818 as audit
from PIL import Image
O=io.BASE+'/qualification';io.local(O).mkdir(parents=True,exist_ok=False);cases=[]
row=dict(PDF_page=98,path='results/E815/v1/render/pages/page-098.png',sha256='a'*64,pixels=[10,12])
cells=[dict(column=a,row=b,literal=f'fixture_{a}_{b}.',confidence='HIGH',uncertainties=[]) for a in range(7) for b in range(11)]
def compare(name,method,*args,valid=True):
    values=[]
    for module in [p,q]:
        try:values.append(getattr(module,method)(*args))
        except (ValueError,KeyError,TypeError,AssertionError):values.append('REJECT')
    assert values[0]==values[1],(name,values);assert (values[0]!='REJECT')==valid,(name,values);cases.append(name);return values[0]
compare('image-valid','image',row)
for key,value in [('PDF_page',True),('PDF_page',97),('path','other.png'),('sha256','g'*64),('pixels',[True,12]),('pixels',[0,12]),('pixels',(10,12))]:
    x=copy.deepcopy(row);x[key]=value;compare('image-'+key+str(len(cases)),'image',x,valid=False)
x=compare('table-all-high','table',cells);assert x['confidence_counts']=={'HIGH':77,'MEDIUM':0,'LOW':0,'UNREADABLE':0}
for key,value in [('column',True),('row',True),('column',1),('row',1),('literal',None),('literal',''),('literal','x'*257),('confidence','CERTAIN'),('confidence','MEDIUM'),('uncertainties','text'),('uncertainties',[0]),('confidence','UNREADABLE')]:
    x=copy.deepcopy(cells);x[0][key]=value;compare('cell-'+key+str(len(cases)),'table',x,valid=False)
for x in [cells[:-1],cells+[cells[0]],cells[::-1],[cells[0]]*77,tuple(cells)]:compare('matrix-structure'+str(len(cases)),'table',x,valid=False)
for status in ['MEDIUM','LOW','UNREADABLE']:
    x=copy.deepcopy(cells);x[7].update(confidence=status,uncertainties=['synthetic uncertainty'])
    if status=='UNREADABLE':x[7]['literal']=None
    result=compare('uncertain-'+status,'table',x);assert result['P1']=='TABLE_RECORDED_WITH_UNCERTAINTY' and result['confidence_counts']['HIGH']==76
base=dict(**row,view_status='COMPLETE',known_development_repeat=True,table_cells=cells,transcription_conventions=[],observations=[],inferences=[],unknowns=[])
compare('observation-complete','observation',base,row)
for key,value in [('known_development_repeat',False),('PDF_page',True),('observations','text'),('view_status','GUESSED'),('transcription_conventions',None)]:
    x=copy.deepcopy(base);x[key]=value;compare('observation-'+key,'observation',x,row,valid=False)
for status in ['PARTIAL','UNREADABLE','TRUNCATED']:
    x=copy.deepcopy(base);x.update(view_status=status,table_cells=[]);assert compare('technical-'+status,'observation',x,row)['P1']=='NO_TABLE_READING'
    x['table_cells']=cells;compare('guessed-after-'+status,'observation',x,row,valid=False)
processes=[]
for name,command,timeout,code,timed in [('success',[io.BUNDLED,'-c','print("ok")'],10,0,False),('failure',[io.BUNDLED,'-c','raise SystemExit(7)'],10,7,False),('timeout',[io.BUNDLED,'-c','import time;time.sleep(30)'],.2,None,True)]:
    x=io.owned(command,O+'/'+name,timeout);io.write(O+'/'+name+'_supervisor.json',x);assert x['child_ended'] and x['timeout']==timed and (code is None or x['returncode']==code);assert all(x[k+'_raw']['bytes']<8192 for k in ['stdout','stderr']);processes.append(name)
try:io.owned([io.BUNDLED,'-c','raise SystemExit(99)'],O+'/success',1)
except AssertionError:cases.append('exclusive-before-launch')
else:raise AssertionError('collision')
saved=audit.R;stages=[]
for mode in ['complete','uncertain','truncated','corrupt-PNG','wrong-dimensions','pending','missing-observation','bad-prior-history']:
    root=io.local(O+'/stage_'+mode);root.mkdir();audit.R=root
    def put(path,x):
        t=root/path;t.parent.mkdir(parents=True,exist_ok=True);t.write_text(json.dumps(x),encoding='utf8')
    (root/'fixture.bin').write_bytes(b'source-free');path=row['path'];t=root/path;t.parent.mkdir(parents=True,exist_ok=True);Image.new('RGB',(10,11) if mode=='wrong-dimensions' else (10,12),'white').save(t)
    if mode=='corrupt-PNG':t.write_bytes(b'not PNG')
    rr=dict(**row);rr['sha256']=hashlib.sha256(t.read_bytes()).hexdigest()
    prior='results/E816/v1/observations/98_observation.json';seal='results/E815/report_artifact_manifest.json';exposure='data/metadata/E817_exposure_log.json'
    put(prior,dict(**rr,view_status='TRUNCATED' if mode=='bad-prior-history' else 'COMPLETE'))
    put(seal,dict(hashes={path:rr['sha256']}));put(exposure,dict(combined_file_ledger=dict(distinct_successful_readings=24,view_events=25,truncated_unread=[4])))
    put('logs/source_history_lookups/E818_manual_history_v1.json',dict(evidence_hashes={x:hashlib.sha256((root/x).read_bytes()).hexdigest() for x in [prior,seal,exposure]}))
    put('data/metadata/E818_preregistration.json',dict(image=rr,prior_complete_visual_views=1,permitted_new_repeat_views=1,source_path='fixture.bin',source_bytes=11,source_sha256=hashlib.sha256(b'source-free').hexdigest(),bindings={}))
    put('data/metadata/E818_code_freeze.json',dict(bindings={},runtime_files=[]));(root/io.BASE).mkdir(parents=True)
    try:audit.pre_view()
    except AssertionError:assert mode=='bad-prior-history';stages.append(dict(mode=mode,expected_pre_view_reject=True,actual_checker_functions=True,synthetic_history_guard_views=True));continue
    assert mode!='bad-prior-history';a=json.loads((root/io.BASE/'pre_view_audit.json').read_text(encoding='utf8'));assert a['ready']==(mode not in ['corrupt-PNG','wrong-dimensions'])
    s=dict(child_ended=True,returncode=0,timeout=False,child_pid=100,parent_pid=99,utc=a['utc'])
    for k in ['stdout','stderr']:
        f=io.BASE+'/pre_view_'+k+'.bin';(root/f).write_bytes(b'');s[k+'_raw']=dict(path=f,sha256=hashlib.sha256(b'').hexdigest())
    put(io.BASE+'/pre_view_supervisor.json',s);put(io.BASE+'/pre_view_launch.json',dict(child_pid=100,parent_pid=99,utc=a['utc']))
    for tag in ['E818_qualification_v1','E818_freeze_v1','OP_E818_pre_view_v1']:
        put('logs/storage_resume_2026_10_03/'+tag+'_guard.json',dict(worker_pid=99,worker_returncode=0,stop_reason=None,storage_events=[],finished_utc=a['utc'],SYNTHETIC=True));(root/'logs/storage_resume_2026_10_03'/str(tag+'.log')).write_text('SYNTHETIC',encoding='utf8')
    if a['ready']:
        folder=root/io.BASE/'observations';folder.mkdir()
        if mode!='missing-observation':put(io.BASE+'/observations/98_view_intent.json',dict(**rr,utc=a['utc']))
        if mode not in ['pending','missing-observation']:
            o=copy.deepcopy(base);o.update(rr);o.update(utc=a['utc'],single_view_attested=True,tool='view_image original')
            if mode=='uncertain':o['table_cells'][7].update(confidence='MEDIUM',uncertainties=['synthetic uncertainty'])
            if mode=='truncated':o.update(view_status='TRUNCATED',table_cells=[]);put(io.BASE+'/observations/stop.json',dict(utc=a['utc'],last_PDF_page=98,reason='INCOMPLETE_NO_RETRY'))
            put(io.BASE+'/observations/98_observation.json',o);gate=p.observation(o,rr);put(io.BASE+'/observations/table_decision.json',dict(utc=a['utc'],**gate,P2='PARTIAL' if mode=='truncated' else 'ONE_KNOWN_DEVELOPMENT_REPEAT',P3='FULL_ENCODER_NOT_READY'))
    success=mode not in ['pending','missing-observation']
    try:audit.final()
    except (ValueError,AssertionError,FileNotFoundError):assert not success,mode
    else:assert success,mode
    stages.append(dict(mode=mode,expected_final_acceptance=success,actual_checker_functions=True,synthetic_history_guard_views=True,no_actual_source_display=True))
audit.R=saved
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',cases=cases,case_count=len(cases),stage_cases=stages,owned_process_cases=processes,no_source_body_or_actual_view=True))
print(json.dumps(dict(status='PASS',checks=len(cases),stage_cases=len(stages),real_owned_process_cases=len(processes))))
