from pathlib import Path
import sys,copy,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E826_io as io,E826_contract as p,E826_reference as q
import tools.audit_E826 as audit
from PIL import Image
O=io.BASE+'/qualification';io.local(O).mkdir(parents=True,exist_ok=False);cases=[]
rows=[dict(PDF_page=i,path=p.PATHS[i],sha256='a'*64,pixels=[10,12]) for i in p.PAGES]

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
for x in [rows[::-1],rows[:-1],rows+[rows[0]],[rows[0]]*2,tuple(rows)]:compare('selection-structure-'+str(len(cases)),'selection',x,valid=False)
intents=[dict(**r,utc=f'2026-01-01T00:00:{2*j:02}Z') for j,r in enumerate(rows)]
obs=[dict(**r,utc=f'2026-01-01T00:00:{2*j+1:02}Z',view_status='COMPLETE',repeated_known_development=True,transcriptions=[dict(subject='fixture',text='synthetic',confidence='HIGH')],observations=[],inferences=[],unknowns=[]) for j,r in enumerate(rows)]
compare('annotation-valid','annotation',obs[0],rows[0]);compare('sequence-valid','sequence',rows,intents,obs,None)
for key,value in [('path','other'),('view_status','GUESSED'),('repeated_known_development',False),('observations','text'),('inferences',[0]),('unknowns',None),('transcriptions','x'),('transcriptions',[dict(subject='x',text='x',confidence='CERTAIN')]),('transcriptions',[dict(subject='',text='x',confidence='HIGH')])]:
    o=copy.deepcopy(obs[0]);o[key]=value;compare('annotation-'+key,'annotation',o,rows[0],valid=False)
for status in ['PARTIAL','UNREADABLE','TRUNCATED']:
    o=copy.deepcopy(obs[:1]);o[-1]['view_status']=status;stop=dict(utc=o[-1]['utc'],last_PDF_page=16,reason='INCOMPLETE_NO_RETRY')
    compare('stopped-'+status,'sequence',rows,intents[:1],o,stop)
    compare('missing-stop-'+status,'sequence',rows,intents[:1],o,None,valid=False)
compare('pending-intent','sequence',rows,intents,obs[:-1],None,valid=False)
compare('unfinished-complete','sequence',rows,intents[:1],obs[:1],None,valid=False)
x=copy.deepcopy(obs);x[0]['view_status']='TRUNCATED';compare('later-after-stop','sequence',rows,intents,x,None,valid=False)
x=copy.deepcopy(intents);x[1]['utc']='2025';compare('wrong-time','sequence',rows,x,obs,None,valid=False)
x=copy.deepcopy(intents);x[1]['PDF_page']=16;compare('wrong-page-order','sequence',rows,x,obs,None,valid=False)
processes=[]
for name,command,timeout,expected,timed in [('success',[io.BUNDLED,'-c','print("ok")'],10,0,False),('failure',[io.BUNDLED,'-c','raise SystemExit(7)'],10,7,False),('timeout',[io.BUNDLED,'-c','import time;time.sleep(30)'],.2,None,True)]:
    x=io.owned(command,O+'/'+name,timeout);io.write(O+'/'+name+'_supervisor.json',x);assert x['child_ended'] and x['timeout']==timed and (expected is None or x['returncode']==expected);assert all(x[k+'_raw']['bytes']<8192 for k in ['stdout','stderr']);processes.append(name)
try:io.owned([io.BUNDLED,'-c','raise SystemExit(99)'],O+'/success',1)
except AssertionError:cases.append('owned-exclusive-before-launch')
else:raise AssertionError('duplicate child')

# Four printed-form records: deliberate synthetic letter aliases and descriptions.
letters=['A','R','M','S'];t=[dict(subject='LETTER_ROW_'+k,text=k,confidence='HIGH') for k in letters]
fs={k:dict(PDF_page=16,transcription_index=j,value=k,shape_description='SYNTHETIC '+k,shape_confidence='HIGH',basis='PRINTED_ALPHABET_ROW') for j,k in enumerate(letters)}
fo=[dict(PDF_page=i,view_status='COMPLETE',transcriptions=copy.deepcopy(t)) for i in [16,31]]
for mode in ['valid','missing','medium-literal','medium-shape','empty-shape','wrong-basis','wrong-role','wrong-value','bool-index','wrong-page','missing-page','incomplete']:
 oo=copy.deepcopy(fo);dd=dict(form_fields=copy.deepcopy(fs))
 if mode=='missing':dd['form_fields']['S']=None
 elif mode=='medium-literal':oo[0]['transcriptions'][3]['confidence']='MEDIUM'
 elif mode=='medium-shape':dd['form_fields']['S']['shape_confidence']='MEDIUM'
 elif mode=='empty-shape':dd['form_fields']['S']['shape_description']=''
 elif mode=='wrong-basis':dd['form_fields']['S']['basis']='MARGINAL_HANDWRITING'
 elif mode=='wrong-role':oo[0]['transcriptions'][3]['subject']='OTHER'
 elif mode=='wrong-value':dd['form_fields']['S']['value']='s'
 elif mode=='bool-index':dd['form_fields']['S']['transcription_index']=True
 elif mode=='wrong-page':dd['form_fields']['S']['PDF_page']=31
 elif mode=='missing-page':dd['form_fields']['S']['PDF_page']=99
 elif mode=='incomplete':oo[0]['view_status']='TRUNCATED'
 vals=[]
 for module in [p,q]:
  try:vals.append(module.forms(oo,dd))
  except (AssertionError,ValueError,KeyError):vals.append('REJECT')
 assert vals[0]==vals[1],(mode,vals)
 if mode=='valid':assert vals[0][0]=='FOUR_PRINTED_FORMS_RECORDED'
 elif mode in ['missing','medium-literal','medium-shape','empty-shape','wrong-page','incomplete']:assert vals[0][0]=='FORMS_PARTIAL_OR_UNKNOWN'
 else:assert vals[0]=='REJECT'
 cases.append('four-forms-'+mode)

# Actual checker functions, synthetic prior receipts and no historical views.
saved=audit.R;stage=[];corrupt_refused=False
for mode in ['complete','stopped','pending','post-stop','corrupt-PNG']:
 root=io.local(O+'/stage_'+mode);root.mkdir();audit.R=root
 def put(path,x):
  target=root/path;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes((json.dumps(x,indent=2)+'\n').encode('utf8'))
 (root/'fixture.bin').write_bytes(b'source-free');h=hashlib.sha256(b'source-free').hexdigest();images=[]
 for page in p.PAGES:
  origin={16:'E820',31:'E824'}[page];path=p.PATHS[page];target=root/path;target.parent.mkdir(parents=True,exist_ok=True);Image.new('RGB',(10,12),'white').save(target)
  if mode=='corrupt-PNG' and page==16:
   raw=target.read_bytes();(root/'original_synthetic16.bin').write_bytes(raw);damaged=bytearray(raw);damaged[29]^=1;target.write_bytes(damaged)
  row=dict(PDF_page=page,path=path,sha256=hashlib.sha256(target.read_bytes()).hexdigest(),pixels=[10,12]);images.append(row)
  put(f'results/{origin}/v1/observations/{page:02}_observation.json',dict(**row,view_status='COMPLETE'))
  put(f'results/{origin}/v1/pre_view_audit.json',dict(ready=True,pages=[row]))
  put(f'results/{origin}/v1/independent_audit.json',dict(P0='PASS_SCOPED_PROVENANCE',source_sha256=h))
 put('data/metadata/E826_preregistration.json',dict(images=images,origin_scopes={'16':'E820','31':'E824'},source_path='fixture.bin',source_sha256=h,bindings={}))
 put('data/metadata/E826_code_freeze.json',dict(bindings={},runtime_files=[]));(root/io.BASE).mkdir(parents=True)
 if mode=='corrupt-PNG':
  try:audit.pre_view()
  except (OSError,SyntaxError,ValueError):corrupt_refused=True
  else:raise AssertionError('corrupt PNG accepted')
  assert not (root/io.BASE/'pre_view_audit.json').exists();cases.append('actual-corrupt-PNG-pre-view-refusal-no-final');continue
 audit.pre_view();a=json.loads((root/io.BASE/'pre_view_audit.json').read_text(encoding='utf8'))
 rawhash=hashlib.sha256(b'').hexdigest();sup=dict(child_ended=True,returncode=0,timeout=False,child_pid=100,parent_pid=99,utc=a['utc'])
 for label in ['stdout','stderr']:
  path=io.BASE+'/pre_view_'+label+'.bin';(root/path).write_bytes(b'');sup[label+'_raw']=dict(path=path,sha256=rawhash)
 put(io.BASE+'/pre_view_supervisor.json',sup);put(io.BASE+'/pre_view_launch.json',dict(child_pid=100,parent_pid=99,utc=a['utc']))
 for tag in ['E826_qualification_v1','E826_freeze_v1','OP_E826_pre_view_v1']:
  put('logs/storage_resume_2026_10_03/'+tag+'_guard.json',dict(worker_pid=99,worker_returncode=0,stop_reason=None,storage_events=[],finished_utc=a['utc'],SYNTHETIC=True));(root/'logs/storage_resume_2026_10_03'/str(tag+'.log')).write_bytes(b'SYNTHETIC')
 count=1 if mode=='stopped' else 2
 for j,row in enumerate(images[:count]):
  v=dict(**row,utc=a['utc']);put(io.BASE+f'/observations/{row["PDF_page"]:02}_view_intent.json',v)
  if mode=='pending' and j==1:continue
  o=dict(**v,view_status='TRUNCATED' if mode in ['stopped','post-stop'] and j==0 else 'COMPLETE',repeated_known_development=True,single_view_attested=True,tool='view_image original',transcriptions=t if j==0 else [],observations=[],inferences=[],unknowns=[],synthetic_no_actual_view=True)
  put(io.BASE+f'/observations/{row["PDF_page"]:02}_observation.json',o)
 if mode=='stopped':put(io.BASE+'/observations/stop.json',dict(utc=a['utc'],last_PDF_page=16,reason='INCOMPLETE_NO_RETRY'))
 put(io.BASE+'/observations/form_decision.json',dict(utc=a['utc'],P1='FORMS_PARTIAL_OR_UNKNOWN' if mode=='stopped' else 'FOUR_PRINTED_FORMS_RECORDED',P2='PARTIAL' if mode=='stopped' else 'TRANSCRIPTION_PREPARATION_ONLY',form_fields=fs,two_independent_derivations_run=False))
 try:audit.final()
 except (ValueError,AssertionError):assert mode in ['pending','post-stop']
 else:assert mode in ['complete','stopped']
 stage.append(dict(mode=mode,actual_checker_functions=True,synthetic_orchestration_no_actual_views=True))
audit.R=saved;assert corrupt_refused
for path in R.glob('tools/*E826*.py'):
 import ast
 ast.parse(path.read_text(encoding='utf8'))
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',cases=cases,case_count=len(cases),stage_cases=stage,corrupt_PNG_pre_view_refused_no_final_claimed=corrupt_refused,owned_process_cases=processes,no_source_body_or_actual_image_views=True))
print(json.dumps(dict(status='PASS',checks=len(cases),stage_cases=len(stage),owned_process_cases=len(processes),corrupt_PNG_refused=corrupt_refused)))

