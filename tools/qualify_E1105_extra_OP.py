"""Additive malformed-envelope/full-ledger and second-anchor-validator controls, all invented."""
from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1105_core as c
from tools.E1105_core import *
from tools.E1105_candidate_B import check
from unittest.mock import patch
guard('OP_E1105_qualification_v1');verify(True)
root=BASE+'/qualification/extra';local(root).mkdir(parents=True,exist_ok=False)
checks=[]
def no(fn):
    try:fn()
    except (AssertionError,ValueError,TypeError,KeyError):return
    raise AssertionError('expected refusal')
env=read(BASE+'/qualification/case_0.json')
for field,value in [('index',True),('tool_raised',1),('call_args',{}),('finished_utc','2000-01-01T00:00:00+00:00')]:
    a=copy.deepcopy(env);a[field]=value;no(lambda:envelope(a));checks.append('envelope_'+field)
for name in ('missing','extra'):
    a=copy.deepcopy(env)
    if name=='missing':a.pop('index')
    else:a['extra']=0
    no(lambda:envelope(a));checks.append('envelope_'+name)
for role in ('A','B'):
    p=root+'/'+role+'.json'
    rec=dict(role=role,owned=True,input=BASE+'/qualification/case_0.json',
      input_SHA256=sha(BASE+'/qualification/case_0.json'),status='COMPLETE',
      value=dict(view=render(b'null').decode(),explicit_error=False,full_value_SHA256=hashlib.sha256(b'null').hexdigest()),
      pid=100 if role=='A' else 200,parent_pid=os.getpid(),runtime_gate=True)
    write(p,rec)
def fake_run(rootpath,role,cmd):
    return dict(returncode=0,timeout=False,child_ended=True,pid=100 if role=='A' else 200,
                parent_pid=os.getpid(),stdout=root+'/'+role+'.json')
with patch.object(c,'run',fake_run),patch.object(c,'write',lambda *args:None):
    actors(root,BASE+'/qualification/case_0.json',True)
    original_strict=c.strict
    for role in ('A','B'):
        for field,value in [('role','X'),('owned',1),('input','altered'),('input_SHA256','0'*64),
                            ('status','OTHER'),('runtime_gate',False),('pid',True),('parent_pid',0),
                            ('value',dict(view='changed',explicit_error=False,full_value_SHA256='0'*64))]:
            def altered(raw,rl=role,f=field,x=value):
                v=original_strict(raw)
                if v.get('role')==rl:v[f]=x
                return v
            with patch.object(c,'strict',altered):no(lambda:actors(root,BASE+'/qualification/case_0.json',True))
            checks.append('instrumented_ledger_'+role+'_'+field)
text='Bliss ISO-IR169 https://itscj.ipsj.or.jp/iso-ir/owned169.pdf'
good=dict(primary=True,usable=True,candidate='https://itscj.ipsj.or.jp/iso-ir/owned169.pdf',
       association=dict(start=0,end=len(text),quote=text),reason='OWNED constructed association.',semantic_observers=1)
assert candidate_check(good,text) is check(good,text) is True
for field,value in [('candidate','https://example.com/a'),('candidate','https://itscj.ipsj.or.jp/'),
 ('candidate','https://itscj.ipsj.or.jp/iso-ir/'),('primary',1),('semantic_observers',True),
 ('association',dict(start=True,end=len(text),quote=text)),('association',dict(start=1,end=len(text),quote=text))]:
    a=copy.deepcopy(good);a[field]=value
    no(lambda:candidate_check(a,text));no(lambda:check(a,text));checks.append('independent_literal_negative_'+field)
for usable,primary in ((False,None),(True,False)):
    a=dict(primary=primary,usable=usable,candidate=None,association=None,reason='OWNED no eligible result.',semantic_observers=1)
    assert candidate_check(a,'') is check(a,'') is primary;checks.append('independent_three_valued')
write(root+'/checks.json',dict(utc=now(),status='PASS_ADDITIVE_OWNED_ONLY',checks=checks,
      count=len(checks),full_ledger_controls_instrumented_not_actual_child_failures=True,
      actual_source_calls=0,primary_scope_or_caps_changed=False,
      code_hashes={p:sha(p) for p in ['tools/qualify_E1105_extra_OP.py','tools/E1105_candidate_B.py']}))
print('E1105 additive owned envelope/ledger/second-anchor checks PASS;',len(checks),'checks; source calls0.')
