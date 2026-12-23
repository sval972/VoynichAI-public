from pathlib import Path
import sys,json,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
from tools.E1000_frame_A import evaluate as A
from tools.E1000_frame_B import evaluate as B
call={'q':'owned'};base=dict(index=0,call_args=call,tool_raised=False,started_utc='2026-10-22T00:00:00+00:00',finished_utc='2026-10-22T00:00:01Z',return_value='owned')
def enc(x):return json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
cases=[]
def check(name,e,failed=(),original=None,raw=None,count=None):
 raw=enc(e)if raw is None else raw;original=enc(e.get('return_value'))if original is None else original
 a=A(raw,original,call);b=B(raw,original,call);assert a==b,name;assert a['failed_checks']==sorted(failed),(name,a['failed_checks'])
 if count is not None:assert a['sizes']['representation_scalars']==count,name
 cases.append(name)
check('valid string',base,count=5)
for name,value,count in [('unicode','𝄞é',2),('empty','',0),('text blocks',{'content':[{'type':'text','text':'ab'},{'type':'image','text':'ignored'},{'type':'text','text':'𝄞'}]},4),('JSON',{'b':1,'a':2},13)]:
 e=dict(base,return_value=value);check(name,e,count=count)
for name,k,v,fail in [('bool index','index',False,'index'),('index one','index',1,'index'),('wrong args','call_args',{},'call_args'),('bad raised','tool_raised',0,'raised_flag'),('naive clock','started_utc','2026-10-22T00:00:00','UTC_clocks'),('offset','started_utc','2026-10-22T00:00:00+01:00','UTC_clocks'),('bad clock','finished_utc','invalid','UTC_clocks'),('backwards','finished_utc','2026-10-21T00:00:00Z','ordered_clocks')]:check(name,dict(base,**{k:v}),[fail])
check('extra field',dict(base,extra=True),['envelope_fields'])
check('original mismatch',base,['saved_return_equality'],enc('different'))
check('original invalid',base,['strict_original_JSON'],b'NaN')
for name,raw in [('duplicate',b'{"x":1,"x":2}'),('nonfinite',b'NaN'),('surrogate',b'"\\ud800"'),('invalid UTF8',b'"\xff"'),('trailing JSON',b'{}{}')]:check(name,base,['strict_wrapper_JSON'],raw=raw)
for n in [16384,16385]:check('representation '+str(n),dict(base,return_value='a'*n),[]if n==16384 else['representation_cap'],count=n)
for n in [2097150,2097151]:check('serialized '+str(n),dict(base,return_value='a'*n),['representation_cap']+([]if n==2097150 else['serialized_return_cap']),count=n)
for n in [4194304,4194305]:
 raw=enc(base);raw+=b' '*(n-len(raw));check('raw '+str(n),base,[]if n==4194304 else['raw_wrapper_cap'],raw=raw)
check('numeric overflow',base,['strict_wrapper_JSON'],raw=b'1e9999')
check('nested numeric overflow',base,['strict_original_JSON'],original=b'{"x":1e9999}')
check('surrogate key',base,['strict_wrapper_JSON'],raw=b'{"\\ud800":0}')
write('results/E1000/v1/qualification_v2.json',dict(utc=now(),status='PASS',cases=cases,owned_only=True,actual_source_read=False,bindings={p:sha(p)for p in ['tools/E1000_frame_A.py','tools/E1000_frame_B.py','tools/qualify_E1000_v2_OP.py']}))
print('E1000 owned strict-frame, Unicode, clock, equality and exact size boundaries PASS:',len(cases))
