from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E937_io as io
from tools.E937_claims import check as A
from tools.E937_claims_reference import check as B
from tools.E937_pipeline import extract
from tools.E844_io import owned,WORKER
assert io.read(io.BASE+'/qualification.json')['status']=='PASS'
wordcases=[]
for count,want in [(25,True),(26,False)]:
 text=' '.join(['word']*count);r=dict(claims=[dict(field='OTHER',scope='UNRESOLVED',literal=text,start=0,end=len(text),interpretation='Owned budget boundary',confidence='HIGH',abstraction='UNKNOWN')],
 observations=[],inferences=[],unknowns=['Owned only'],public_native_example_observed=False)
 for fn in [A,B]:
  try:v=fn(r,text);ready=True
  except(ValueError,TypeError,KeyError):v=None;ready=False
  assert ready==want
  if ready:assert v['literal_words']==25 and v['prediction_pass']is False and v['secondary_TRAIN_prediction_pass']is False
 wordcases.append(dict(words=count,accepted=want))
root=io.BASE+'/qualification/boundary_controls';io.local(root).mkdir(exist_ok=False);source=root+'/owned.html';io.local(source).write_bytes(b'<p>Owned</p>');rows=[]
for name,code,limit in [('failure','raise SystemExit(7)',5),('missing','pass',5),('deadline','import time;time.sleep(5)',.1)]:
 def actor(command,stem,timeout):return owned([WORKER,'-I','-S','-B','-c',code],stem,limit)
 out=root+'/'+name;actors=extract(source,out,synthetic=True,owner=actor)
 assert len(actors)==1;summary=io.read(out+'/summary.json');t=io.read(actors[0]['terminal'])
 assert summary['all_owned_children_ended']and t['child_ended']and t['timeout']==(name=='deadline')and(t['returncode']==0)==(name=='missing')
 assert not io.local(out+'/producer.json').exists()and not io.local(out+'/reference.json').exists()
 rows.append(dict(name=name,partial_branch_stopped_after_first_actor=True,all_owned_children_ended=True,
 deliberate_injected_command_not_a_real_source_worker_provenance_pass=True))
io.write(io.BASE+'/boundary_qualification.json',dict(utc=io.now(),status='PASS',word_cases=wordcases,injected_real_process_partial_controls=rows,
 original_full_qualification_unchanged=True,owned_only=True,network_requests=0,no_actual_source_or_criterion_change=True))
print('E93725/26word boundary and real injected extractor failure/missing/deadline branch controls PASS; no source.')
