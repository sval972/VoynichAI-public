from pathlib import Path
import sys,json,hashlib,copy,os,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E845_io as io,E845_contract as p,E845_reference as q,E845_review as review
from tools.E845_verify import check_run
from tools.E845_review_verify import check as check_review
from tools.E845_preflight import validate
from tools.E844_reference import scan
from tools.run_E845 import pipeline
OUT=io.BASE+'/qualification';io.local(OUT).mkdir(parents=True,exist_ok=False);cases=[]
reading=io.read('data/metadata/E844_preregistration.json');text='ب، اَب ام اخ اهل اكل ابر اثر اسم ج د';raw=('<p>'+text+'</p>').encode();tokens=scan(text,set(reading['letters']),set(reading['removed_marks']))
meta=dict(path='SYNTHETIC_PARAGRAPH',book_path='SYNTHETIC_BOOK',source_byte_start=0,source_byte_end=len(raw),source_raw_sha256=hashlib.sha256(raw).hexdigest(),view_eligibility=['SYNTHETIC_VIEW'],paragraph_literal_notation=False,paragraph_annotation_ids=[])
run=dict(paragraph=meta['path'],first_ordinal=1,last_ordinal=8,length=8,initial_codepoint=1575,normalized_token_SHA256=[hashlib.sha256(x['normalized_core'].encode()).hexdigest() for x in tokens[1:9]],views=['SYNTHETIC_VIEW'])
sample=dict(sample=dict(view='SYNTHETIC_VIEW',quota_met=True,paragraphs=[dict(metadata=meta,chunks=tokens)]))
reg=dict(SYNTHETIC=True,book_path='SYNTHETIC_BOOK',locations=[run],context_each_side=10,max_tokens=120,max_display_scalars=8192)
a=p.extract(reg,[sample],lambda _:raw);b=q.extract(reg,[sample],lambda _:raw,reading);assert a==b and len(a[0]['tokens'])==11;cases.append('independent-full-context-extraction')
assert a[0]['tokens'][1]['surface']=='اَب' and a[0]['tokens'][1]['normalized_core']=='اب';cases.append('literal-surface-vowel-preserved')
for side in [0,1,2,20]:
 rr={**reg,'context_each_side':side};aa=p.extract(rr,[sample],lambda _:raw);assert aa==q.extract(rr,[sample],lambda _:raw,reading);cases.append('context-clamp-'+str(side))
short=copy.deepcopy(sample);short['sample']['paragraphs'][0]['chunks']=tokens[:9];assert len(p.extract(reg,[short],lambda _:raw)[0]['tokens'])==9;cases.append('selected-quota-tail-clamp')
bad=copy.deepcopy(sample);bad['sample']['paragraphs'][0]['chunks'].pop(3)
for label,rr,ss in [('missing-ordinal',reg,[bad]),('duplicate-location',{**reg,'locations':[run,run]},[sample]),('foreign-book',{**reg,'book_path':'CLOSED'},[sample]),('token-budget',{**reg,'max_tokens':2},[sample])]:
 for fn in [lambda:p.extract(rr,ss,lambda _:raw),lambda:q.extract(rr,ss,lambda _:raw,reading)]:
  try:fn()
  except (AssertionError,ValueError):pass
  else:raise AssertionError(label)
 cases.append('reject-'+label)
for label,wrong in [('source-bytes',b'<p>bad</p>'),('empty',b'')]:
 for fn in [lambda:p.extract(reg,[sample],lambda _:wrong),lambda:q.extract(reg,[sample],lambda _:wrong,reading)]:
  try:fn()
  except AssertionError:pass
  else:raise AssertionError(label)
 cases.append('reject-'+label)
badreg=copy.deepcopy(reg);badreg['locations'][0]['normalized_token_SHA256'][0]='0'*64
for fn in [lambda:p.extract(badreg,[sample],lambda _:raw),lambda:q.extract(badreg,[sample],lambda _:raw,reading)]:
 try:fn()
 except AssertionError:pass
 else:raise AssertionError('hash')
cases.append('reject-token-hash')
shown=p.display(a,8192);assert 'اَب' in shown and '1*:' in shown and shown.encode().decode('utf8')==shown;cases.append('literal-display-UTF8-and-markers')
try:p.display(a,1)
except ValueError:cases.append('oversized-display-stop')
else:raise AssertionError('display')
io.local(OUT+'/source.xml').write_bytes(raw);bundle=OUT+'/bundle.json';io.write(bundle,dict(SYNTHETIC=True,samples=[sample],source_path=OUT+'/source.xml',reading=reading));reg['bundle_path']=bundle
stages=[]
for mode in ['good','disagreement','producer_failed','reference_failed','deadline','missing_complete','comparison_corrupt']:
 root=OUT+'/stage_'+mode;io.local(root).mkdir();rp=root+'/registration.json';io.write(rp,reg)
 def owned(command,stem,timeout):
  who=command[4]
  if mode in ['producer_failed','reference_failed'] and who==mode.split('_')[0]:
   x=io.owned([io.WORKER,'-X','utf8','-c','raise SystemExit(7)'],stem,timeout);launch=io.read(stem+'_launch.json');io.local(stem+'_launch.json').rename(io.local(stem+'_original_launch.json'));launch['command']=command;launch['SYNTHETIC']=True;io.write(stem+'_launch.json',launch);return {**x,'command':command}
  x=io.owned(command,stem,timeout)
  if mode=='disagreement' and who=='producer':
   value=io.read(stem+'/complete.json');io.local(stem+'/complete.json').rename(io.local(stem+'/original_complete.json'));value['rows'][0]['distinct_normalized_words_in_run']+=1;io.write(stem+'/complete.json',value)
  if mode=='missing_complete' and who=='reference':io.local(stem+'/complete.json').rename(io.local(stem+'/preserved_missing_complete.json'))
  return x
 ticks=iter([0,181,181]) if mode=='deadline' else None;pipeline(rp,root+'/run',owner=owned,clock=(lambda:next(ticks)) if ticks else time.monotonic)
 if mode=='comparison_corrupt':
  path=root+'/run/comparison.json';value=io.read(path);io.local(path).rename(io.local(root+'/run/original_comparison.json'));value['equal']=False;io.write(path,value)
  try:check_run(rp,root+'/run')
  except AssertionError:stages.append(dict(mode=mode,corruption_rejected=True))
  else:raise AssertionError(mode)
 else:
  result=check_run(rp,root+'/run');assert result['P0']==('PASS_SCOPED_PROVENANCE' if mode in ['good','disagreement'] else 'PARTIAL_REQUIRED_STAGE_OR_DEADLINE')
  if mode=='disagreement':assert result['P1']=='NOT_QUALIFIED'
  stages.append(dict(mode=mode,P0=result['P0'],P1=result['P1']))
recordcases=[]
for mode in ['COMPLETE','PARTIAL','TRUNCATED','BAD_UTF8','BAD_SCALAR']:
 base=OUT+'/record_'+mode;io.local(base).mkdir();io.write(base+'/intent.json',dict(utc=io.now(),contexts=1,SYNTHETIC=True));io.write(base+'/contexts.json',a)
 path=base+'/input.json'
 if mode=='BAD_UTF8':io.local(path).write_bytes(b'\xff')
 elif mode=='BAD_SCALAR':io.local(path).write_bytes(b'{"status":"COMPLETE","complete_contexts":1,"note":"\\ud800"}')
 else:
  with io.local(path).open('x',encoding='utf8') as f:json.dump(dict(status=mode,complete_contexts=1 if mode=='COMPLETE' else 0,note='Synthetic UTF8 العربية \U0001f642 combining ا\u0301 retained.'),f,ensure_ascii=False)
 x=io.owned([io.WORKER,'-X','utf8','tools/record_E845.py','receipt',path,base],base+'/receipt_child',10);io.write(base+'/receipt_terminal.json',x);assert x['child_ended'] and not x['timeout'] and (x['returncode']==0)==(mode not in ['BAD_UTF8','BAD_SCALAR'])
 if mode=='COMPLETE':
  ap=base+'/annotation_input.json';io.write(ap,dict(observations=[dict(ordinal=0,category='UNKNOWN',confidence='UNKNOWN',reason='Synthetic العربية 🙂 literal byte round trip.',uncertainty='No real semantic inference.')]))
  y=io.owned([io.WORKER,'-X','utf8','tools/record_E845.py','annotations',ap,base],base+'/annotation_child',10);io.write(base+'/annotation_terminal.json',y);assert y['child_ended'] and y['returncode']==0 and check_review(base,a)=='COMPLETE_SINGLE_OBSERVER_CONTEXT_REVIEW'
 elif mode in ['PARTIAL','TRUNCATED']:assert check_review(base,a)=='PARTIAL_OR_UNKNOWN'
 recordcases.append(dict(mode=mode,returncode=x['returncode'],child_ended=x['child_ended']))
for v in [dict(status='COMPLETE',complete_contexts=0,note='bad'),dict(status='BAD',complete_contexts=1,note='bad'),dict(status='COMPLETE',complete_contexts=True,note='bad')]:
 try:review.receipt(v,dict(contexts=1,intent_sha256='SYNTHETIC'))
 except AssertionError:cases.append('invalid-reader-receipt-'+str(len(cases)))
 else:raise AssertionError('receipt')
for category in ['BAD',None]:
 v=dict(observations=[dict(ordinal=0,category=category,confidence='LOW',reason='bad',uncertainty='synthetic')])
 try:review.annotations(v,dict(status='COMPLETE'),a)
 except AssertionError:cases.append('invalid-annotation-'+str(category))
 else:raise AssertionError('annotation')
controls=[]
for label,code,timeout in [('success','print(1)',5),('failure','raise SystemExit(7)',5),('timeout','import time;time.sleep(5)',0.1)]:
 x=io.owned([io.WORKER,'-X','utf8','-c',code],OUT+'/process_'+label,timeout);io.write(OUT+'/process_'+label+'_terminal.json',x);assert x['child_ended'] and x['timeout']==(label=='timeout') and (x['returncode']==0)==(label=='success');controls.append(dict(mode=label,returncode=x['returncode'],timeout=x['timeout'],child_ended=True))
ag=dict(script='tools/register_E845.py',worker_returncode=0,storage_events=[],stop_reason=None,started_utc='2000-01-01T00:00:00+00:00',finished_utc='2000-01-01T00:00:02+00:00');bg={**ag,'script':'tools/qualify_E845.py','started_utc':'2000-01-01T00:00:03+00:00','finished_utc':'2000-01-01T00:00:04+00:00'};rr=dict(utc='2000-01-01T00:00:01+00:00');assert validate(rr,ag,bg);cases.append('prospective-guard-positive')
for k,v in [('script','BAD'),('worker_returncode',True),('worker_returncode',1),('storage_events',[154]),('stop_reason','DISK'),('started_utc','2000-01-01T00:00:03+00:00'),('started_utc','2000-01-01T00:00:00')]:
 try:validate(rr,{**ag,k:v},bg)
 except (AssertionError,TypeError,ValueError):cases.append('guard-reject-'+str(len(cases)))
 else:raise AssertionError('guard')
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',source_free=True,cases=cases,case_count=len(cases),actual_staged_cases=stages,actual_recorder_cases=recordcases,real_owned_process_controls=controls,no_actual_literal_context_created_or_read=True,negative_final_branches_qualified=True));print(json.dumps(dict(status='PASS',cases=len(cases),stages=len(stages),recorders=len(recordcases))))
