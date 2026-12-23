"""Finite source-free event, selection, Unicode, process and final-path checks."""
from pathlib import Path
import sys,json,hashlib,copy,os
from itertools import product,groupby,permutations
from fractions import Fraction as F
from decimal import Decimal as D
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E844_io as io,E844_contract as p,E844_reference as q
from tools.E844_assessment import assess
from tools.E844_verify import verify,check_run
from tools.run_E844 import pipeline
OUT=io.BASE+'/qualification_v2';io.local(OUT).mkdir(parents=True,exist_ok=False);cases=[]
def sample(word,view='SYNTHETIC_PRIMARY',path='SYNTHETIC_FIT'):
 rows=[dict(ordinal=i,eligible=x is not None,normalized_core=x or '',paragraph_text_start=i*2,paragraph_text_end=i*2+1) for i,x in enumerate(word)]
 return dict(view=view,N=sum(x is not None for x in word),quota_met=True,paragraphs=[dict(metadata=dict(path=path,book_path='SYNTHETIC_BOOK',view_eligibility=[view]),chunks=rows)])
def compare(s,r):
 a=p.analyze(s,r);b=q.analyze(s,r)
 for k in ['view','N','segments','windows','initial_counts','maximum_run','maximal_qualifying_runs','matching_windows','run_records','iid_expected_exact','probability_or_p_value']:assert a[k]==b[k],k
 for k in ['iid','permutation']:assert F(D(b[k+'_expected_bounds']['lower']))<=F(D(a[k+'_expected_point']))<=F(D(b[k+'_expected_bounds']['upper']))
 return a,b
truth=[];unique=0
for m,maxn in [(2,10),(3,7)]:
 for n in range(maxn+1):
  totals={r:dict(event=0,windows=0) for r in [2,3,4,8]}
  for word in product('abc'[:m],repeat=n):
   unique+=1;lengths=[sum(1 for _ in v) for _,v in groupby(word)]
   for r in totals:
    a,b=compare(sample(word),r);want=sum(max(x-r+1,0) for x in lengths);assert a['matching_windows']==want and a['maximum_run']==max(lengths,default=0)
    assert bool(a['maximal_qualifying_runs'])==any(x>=r for x in lengths);totals[r]['event']+=bool(a['maximal_qualifying_runs']);totals[r]['windows']+=want
  truth.extend(dict(m=m,n=n,r=r,total=m**n,**v) for r,v in totals.items())
assert unique==5327 and len(truth)==76
io.write(OUT+'/enumeration_truth.json',dict(unique_opaque_strings=unique,dependent_questions=len(truth),rows=truth));cases.append('5327-direct-streams-76-dependent-questions')
for word in ['aabb','aaab','aaabbc','aaaaabbb','aaaaaaaa']:
 words=set(permutations(word))
 for r in [2,3,4,8]:
  truth=F(sum(sum(len(set(w[i:i+r]))==1 for i in range(max(len(w)-r+1,0))) for w in words),len(words));b=q.analyze(sample(word),r);a=p.analyze(sample(word),r)
  assert F(D(b['permutation_expected_bounds']['lower']))<=truth<=F(D(b['permutation_expected_bounds']['upper']))
  assert abs(F(D(a['permutation_expected_point']))-truth)<=F(1,10**70)
  cases.append('exact-multiset-permutation-'+word+'-r'+str(r))
for word,want in [('aaaaaaaa',1),('aaaaaaaaa',2),('aaaaaaaabbbbbbbb',2)]:assert compare(sample(word),8)[0]['matching_windows']==want;cases.append('r8-overlap-'+str(len(cases)))
broken=sample(list('aaaa')+[None]+list('aaaa'));assert compare(broken,8)[0]['matching_windows']==0;cases.append('invalid-break')
two=sample('aaaa');two['paragraphs']+=sample('aaaa',path='SYNTHETIC_SECOND')['paragraphs'];two['N']=8;assert compare(two,8)[0]['matching_windows']==0;cases.append('paragraph-break')
for r in [True,1,0,-2]:
 for fn in [p.analyze,q.analyze]:
  try:fn(sample('a'),r)
  except ValueError:pass
  else:raise AssertionError('domain')
 cases.append('bad-r-'+str(r))
reg=io.read('data/metadata/E844_preregistration.json');letters=reg['letters'];marks=reg['removed_marks']
from src.corpus.arabic_electronic import chunks
texts=['أَب ب، ج','ا\u0654 ب','<ب> [ج]','بـ ج','ب1 ج','ب،ج د','\tب\nج\u00a0د','ُ ب','ب\U0001f600 ج','ب < > ج','ء آ أ ؤ إ ئ ٱ','']
for j,text in enumerate(texts):
 a=[{k:x[k] for k in ['ordinal','eligible','normalized_core','paragraph_text_start','paragraph_text_end']} for x in chunks(text,letters,marks)];assert a==q.scan(text,set(letters),set(marks));cases.append('unicode-scanner-'+str(j))
for raw in [b'\xff',b'{"x":1,"x":2}',b'{"x":NaN}',b'{"x":"\\ud800"}']:
 try:io.decode(raw)
 except (ValueError,UnicodeError):pass
 else:raise AssertionError('strict JSON')
 cases.append('strict-json-'+str(len(cases)))
prefix=lambda book,tail:('{"paragraph":"P","book_path":'+json.dumps(book)+','+tail).encode()
assert p.target_row(prefix('OTHER','"body":invalid}'),'SYNTHETIC_BOOK') is None;cases.append('other-book-body-not-decoded')
assert p.target_row(prefix('SYNTHETIC_BOOK','"body":invalid}'),'SYNTHETIC_BOOK',{'NOT_P'}) is None;cases.append('inactive-paragraph-body-not-decoded')
valid=prefix('SYNTHETIC_BOOK','"eligible":true}');assert p.target_row(valid,'SYNTHETIC_BOOK')['eligible'];cases.append('qualified-compact-metadata-prefix')
assert p.target_row(b'{ "paragraph" : "P" , "book_path" : "OTHER", "body":invalid }','SYNTHETIC_BOOK') is None;cases.append('spaced-metadata-prefix')
try:p.target_row(b'{"book_path":"OTHER","paragraph":"P"}','SYNTHETIC_BOOK')
except ValueError:cases.append('unsupported-schema-stop')
else:raise AssertionError('schema')
meta=dict(path='P',book_path='SYNTHETIC_BOOK',view_eligibility=['SYNTHETIC_PRIMARY'],source_raw_sha256='',choice_excluded=False,paragraph_literal_notation=False,paragraph_annotation_ids=[])
raw='<p>أَب ب، ج</p>'.encode();meta['source_raw_sha256']=hashlib.sha256(raw).hexdigest();assert q.fragment(raw,{**meta,'view_eligibility':['INCLUSIVE','UNMARKED_PARAGRAPHS']},reg)==q.scan('أَب ب، ج',set(letters),set(marks));cases.append('raw-XML-fragment-and-sourcehash')
bad={**meta,'source_raw_sha256':'0'*64}
try:q.fragment(raw,bad,reg)
except AssertionError:cases.append('wrong-fragment-hash-reject')
else:raise AssertionError('sourcehash')
s=sample(['a',None,'b','c']);rows=[dict(paragraph='P',book_path='SYNTHETIC_BOOK',**x) for x in s['paragraphs'][0]['chunks']];selected=p.choose([meta],[rows],dict(views=['SYNTHETIC_PRIMARY'],book_path='SYNTHETIC_BOOK',quota=2));assert selected[0]['N']==2 and [x['ordinal'] for x in selected[0]['paragraphs'][0]['chunks']]==[0,1,2];cases.append('exact-quota-with-invalid-retention')
try:p.choose([{**meta,'book_path':'CLOSED'}],[rows],dict(views=['SYNTHETIC_PRIMARY'],book_path='SYNTHETIC_BOOK',quota=2))
except ValueError:cases.append('closed-role-refused')
else:raise AssertionError('role')
small=sample('aaaaaaaa');synthetic=dict(SYNTHETIC=True,views=['SYNTHETIC_PRIMARY'],quota=8,run_length=8,max_expectation_interval_width='1e-35',samples=[small]);a,b=compare(small,8);produced=[dict(sample=small,summary=a)];reference=[dict(sample=small,summary=b)];assessment=assess(produced,reference,synthetic,F(1,10**8));assert verify(produced,reference,synthetic,F(1,10**8),assessment);cases.append('valid-assessment')
for key in ['P1','P2','P3','rows']:
 bad=copy.deepcopy(assessment);bad[key]=False
 try:verify(produced,reference,synthetic,F(1,10**8),bad)
 except AssertionError:cases.append('corrupt-assessment-'+key)
 else:raise AssertionError('certificate')
stages=[]
for mode in ['good','disagreement','producer_failed','reference_failed','deadline','missing_complete','analysis_corrupt']:
 root=OUT+'/stage_'+mode;io.local(root).mkdir();rp=root+'/registration.json';io.write(rp,synthetic)
 def owner(command,stem,timeout):
  who=command[4]
  if mode in ['producer_failed','reference_failed'] and who==mode.split('_')[0]:
   return io.owned([io.WORKER,'-X','utf8','-c','raise SystemExit(7)'],stem,timeout) | {'command':command}
  result=io.owned(command,stem,timeout)
  if who=='reference' and mode=='missing_complete':io.local(stem+'/complete.json').rename(io.local(stem+'/preserved_missing_complete.json'))
  if who=='producer' and mode=='disagreement':
   path=stem+'/complete.json';before=io.read(path);io.local(path).rename(io.local(stem+'/original_complete.json'));before['rows'][0]['summary']['matching_windows']+=1;io.write(path,before)
  return result
 # Preserve true launch command in failure controls; they are synthetic evidence.
 def injected(command,stem,timeout):
  x=owner(command,stem,timeout)
  if mode in ['producer_failed','reference_failed'] and command[4]==mode.split('_')[0]:
   l=io.read(stem+'_launch.json');io.local(stem+'_launch.json').rename(io.local(stem+'_original_launch.json'));l['command']=command;l['SYNTHETIC']=True;io.write(stem+'_launch.json',l)
  return x
 ticks=iter([0,301,301]) if mode=='deadline' else None
 result=pipeline(rp,root+'/run',F(1,10**8),owner=injected,clock=(lambda:next(ticks)) if ticks else __import__('time').monotonic)
 if mode=='analysis_corrupt':
  path=root+'/run/analysis.json';v=io.read(path);io.local(path).rename(io.local(root+'/run/original_analysis.json'));v['value']['P1']='BAD';io.write(path,v)
  try:check_run(rp,root+'/run',F(1,10**8))
  except AssertionError:stages.append(dict(mode=mode,corruption_rejected=True))
  else:raise AssertionError(mode)
 else:
  checked=check_run(rp,root+'/run',F(1,10**8));assert checked['P0']==('PASS_SCOPED_PROVENANCE' if mode in ['good','disagreement'] else 'PARTIAL_REQUIRED_STAGE_OR_DEADLINE')
  if mode=='disagreement':assert result['P1']=='NOT_QUALIFIED_OR_NOT_READY'
  stages.append(dict(mode=mode,P0=checked['P0'],P1=result['P1'] if result else None))
controls=[]
for name,code,timeout in [('success','print(1)',5),('failure','raise SystemExit(7)',5),('timeout','import time;time.sleep(5)',0.1)]:
 x=io.owned([io.WORKER,'-X','utf8','-c',code],OUT+'/process_'+name,timeout);io.write(OUT+'/process_'+name+'_terminal.json',x);assert x['child_ended'] and x['timeout']==(name=='timeout') and (x['returncode']==0)==(name=='success');controls.append(dict(name=name,returncode=x['returncode'],timeout=x['timeout'],child_ended=True))
io.write(io.BASE+'/qualification_v2.json',dict(utc=io.now(),status='PASS',source_free=True,case_count=len(cases),cases=cases,exhaustive_questions=76,unique_opaque_strings=5327,actual_stage_driver_cases=stages,real_owned_process_controls=controls,negative_final_branches_qualified=True,no_actual_source_selection_or_counts=True));print(json.dumps(dict(status='PASS',cases=len(cases),stages=len(stages),strings=5327)))
