from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1002_io as io
from tools.E1002_assessment import NAMES,assess
from tools.E1002_report import render
p={'window':'one character; twenty drawers; training and evaluation partitions.','explicit_tool_or_service_error':False}
quotes=['one character','twenty drawers','training and evaluation partitions.'];evidence={}
for n,q in zip(NAMES,quotes):start=p['window'].index(q);evidence[n]=dict(start=start,end=start+len(q),paraphrase='Owned explicit assertion.')
a=dict(documentary_window_available=True,availability_reason='OWNED_DOCUMENTARY',support={n:True for n in NAMES},evidence=evidence);r=assess(p,a);assert r['prediction_pass']is True
unknown=dict(documentary_window_available=False,availability_reason='OWNED_UNAVAILABLE',support={n:None for n in NAMES},evidence={n:None for n in NAMES});assert assess(None,unknown)['prediction_pass']is None
negative=copy.deepcopy(a);negative['support'][NAMES[1]]=False;negative['evidence'][NAMES[1]]=None;assert assess(p,negative)['prediction_pass']is False
cases=[]
for name,patch,projection in [('bool span',lambda x:x['evidence'][NAMES[0]].update(start=True),p),('outside span',lambda x:x['evidence'][NAMES[0]].update(end=10000),p),('unsupported evidence',lambda x:x['support'].update({NAMES[0]:False}),p),('bool flag',lambda x:x['support'].update({NAMES[0]:1}),p),('missing key',lambda x:x['support'].pop(NAMES[0]),p),('service source',lambda x:None,dict(p,explicit_tool_or_service_error=True)),('missing source',lambda x:None,None)]:
 x=copy.deepcopy(a);patch(x)
 try:assess(projection,x)
 except ValueError:cases.append(name)
 else:raise AssertionError(name)
large=dict(p,window='owned '*40);x=copy.deepcopy(a);x['evidence']={n:dict(start=0,end=len(large['window']),paraphrase='owned')for n in NAMES}
try:assess(large,x)
except ValueError:cases.append('total quote cap')
else:raise AssertionError('quote cap')
for x in [a,unknown,negative]:
 result=assess(p if x['documentary_window_available']else None,x);s=render({},result,x);assert all(k in s for k in ['**Question.**','**Approach.**','**Findings.**','**Limitations.**','**Next step.**','not verified annotation facts'if result['prediction_pass']is not None else'remains unknown'])
io.write(io.BASE+'/assessment_qualification.json',dict(utc=io.now(),status='PASS',positive_negative_unavailable=True,refusals=cases,one_semantic_observer_only=True,no_actual_source=True,bindings={p:io.sha(p)for p in ['tools/E1002_assessment.py','tools/E1002_report.py','tools/qualify_E1002_assessment_OP.py']}));print('E1002 source-assertion frame/evidence-span/quote-cap/null/plain-language checks PASS.')
