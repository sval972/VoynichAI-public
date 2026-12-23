from pathlib import Path
import sys,copy,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1003_io as io
from tools.E1003_metadata_A import project as A
from tools.E1003_metadata_B import project as B
from tools.E1003_owned_packets import defaults,pair
root=io.BASE+'/qualification/metadata';io.local(root).mkdir(parents=True,exist_ok=False);cases=[]
def check(name,values=None,expected=True,**kwargs):
 paths=pair(root+'/'+name,values=values,**kwargs);before={p:io.sha(p)for p in paths};a=A(paths);b=B(paths);assert a==b and a['prediction_pass']is expected,name;assert 'owned private source error'not in json.dumps(a)
 for p,h in before.items():assert io.sha(p)==h
 cases.append(name);return a
check('positive')
for name,slot,field,value,expected in [('wrong name',0,'full_name','other/omniglot',False),('case difference',0,'full_name','Brendenlake/omniglot',False),('default differs',0,'default_branch','main',True),('private flag retained',0,'private',True,True),('license null',0,'license',None,True),('wrong branch',1,'ref','refs/heads/main',False)]:
 values=list(defaults());values[slot][field]=value;a=check(name,values,expected)
 if name=='default differs':assert a['repository']['default_branch_is_literal_master']is False
 if name=='license null':assert a['repository']['license']is None
for name,key,value in [('object type','type','blob'),('uppercase SHA','sha','A'*40),('short SHA','sha','a'*39),('nonhex SHA','sha','g'*40)]:
 values=list(defaults());values[1]['object'][key]=value;check(name,values,False)
values=list(defaults());values[0].pop('license');a=check('license missing',values);assert a['repository']['license_field_present']is False
values=list(defaults());values[0]['license']['spdx_id']='NOASSERTION';a=check('license unknown designation',values);assert a['repository']['license']['spdx_id']=='NOASSERTION'
for slot in range(2):check('transport '+str(slot),expected=None,error_slot=slot);check('status '+str(slot),expected=None,status_slot=slot)
bad=[]
def refuse(name,values=None,bodies=None,edit=None):
 paths=pair(root+'/'+name,values=values,bodies=bodies)
 if edit is not None:
  p=io.read(paths[0]);edit(p);io.local(paths[0]).write_text(json.dumps(p,ensure_ascii=True,indent=2)+'\n',encoding='utf8')
 for f in [A,B]:
  try:f(paths)
  except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError):pass
  else:raise AssertionError(name)
 bad.append(name)
for name,slot,field,value in [('IDbool',0,'id',True),('flagint',0,'private',0),('nameNone',0,'full_name',None),('bad license',0,'license','owned'),('refNone',1,'ref',None),('objectNone',1,'object',None)]:
 values=list(defaults());values[slot][field]=value;refuse(name,values)
repo,ref=defaults();valid_ref=json.dumps(ref).encode();valid_repo=json.dumps(repo).encode()
for name,body in [('duplicate',b'{"id":1,"id":2}'),('NaN',b'NaN'),('overflow',b'1e9999'),('surrogate',b'"\\ud800"'),('bad UTF8',b'"\xff"'),('trailing',b'{}{}'),('root null',b'null'),('root array',b'[]')]:refuse(name,bodies=[body,valid_ref])
for name,edit in [('slot bool',lambda p:p.update(slot_index=False)),('wrong URL',lambda p:p.update(url='https://owned.invalid/')),('HEAD forbidden',lambda p:p.update(method='HEAD')),('bad entity hash',lambda p:p.update(complete_entity_SHA256='0'*64)),('bool bytecount',lambda p:p.update(complete_entity_bytes=True)),('unknown state',lambda p:p.update(source_status='UNKNOWN')),('header decision',lambda p:p['header_decision'].update(MIME='text/html')),('clock naive',lambda p:p.update(started_utc='2026-10-22T00:00:00')),('calls bool',lambda p:p.update(logical_open_calls=True)),('missing packet field',lambda p:p.pop('no_redirect_or_link_follow'))]:refuse(name,edit=edit)
io.write(io.BASE+'/metadata_qualification.json',dict(utc=io.now(),status='PASS',positive_negative_unknown_cases=cases,strict_refusals=bad,all_owned_only_no_external_requests=True,license_metadata_not_rights=True,no_case_or_branch_or_SHA_repair=True,bindings={p:io.sha(p)for p in ['tools/E1003_metadata_A.py','tools/E1003_metadata_B.py','tools/E1003_owned_packets.py','tools/qualify_E1003_metadata_OP.py','tools/E1000_frame_A.py','tools/E1000_frame_B.py','tools/E977_headers_A.py','tools/E977_headers_B.py']}));print('E1003 independent packet/hash/header/strictJSON/metadata/literal/unknown checks PASS:',len(cases),len(bad))
