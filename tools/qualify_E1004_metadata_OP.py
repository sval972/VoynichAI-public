from pathlib import Path
import sys,copy,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1004_io as io
from tools.E1004_metadata_A import project as A
from tools.E1004_metadata_B import project as B
from tools.E1004_owned_packets import defaults,pair
root=io.BASE+'/qualification/metadata';io.local(root).mkdir(parents=True,exist_ok=False);good=[];bad=[]
def check(name,values=None,expected=True,**kwargs):
 paths=pair(root+'/'+name,values=values,**kwargs);before={p:io.sha(p)for p in paths};a=A(paths);b=B(paths);assert a==b and a['prediction_pass']is expected,name;s=json.dumps(a);assert all(x not in s for x in ['owned@example.invalid','Owned unselected prose'])
 for p,h in before.items():assert io.sha(p)==h
 good.append(name);return a
check('positive')
for name,field,value in [('wrong commit','sha','c'*40),('uppercase commit','sha','A'*40),('wrong commit URL','url','https://owned.invalid/commit')]:
 values=defaults();values[0][field]=value;check(name,values,False)
for name,field,value in [('short tree SHA','sha','b'*39),('uppercase tree SHA','sha','B'*40),('nonhex tree SHA','sha','g'*40),('wrong tree URL','url','https://owned.invalid/tree')]:
 values=defaults();values[0]['tree'][field]=value;check(name,values,False)
values=defaults();values[0]['unused']={'author_text':'not interpreted','future_field':[1,2]};check('extra fields retained unselected',values)
check('transport unavailable',expected=None,error_slot=0);check('status unavailable',expected=None,status_slot=0)
def refuse(name,values=None,bodies=None,edit=None):
 paths=pair(root+'/'+name,values=values,bodies=bodies)
 if edit is not None:p=io.read(paths[0]);edit(p);io.local(paths[0]).write_text(json.dumps(p,ensure_ascii=True,indent=2)+'\n',encoding='utf8')
 for f in [A,B]:
  try:f(paths)
  except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError):pass
  else:raise AssertionError(name)
 bad.append(name)
for name,field,value in [('sha bool','sha',True),('URL none','url',None),('tree none','tree',None),('tree array','tree',[])]:
 values=defaults();values[0][field]=value;refuse(name,values)
for name,field,value in [('tree SHA bool','sha',False),('tree URL none','url',None),('tree oversized URL','url','x'*1025)]:
 values=defaults();values[0]['tree'][field]=value;refuse(name,values)
values=defaults();values[0]['tree'].pop('sha');refuse('missing tree SHA',values)
for name,body in [('duplicate',b'{"sha":"a","sha":"b"}'),('NaN',b'NaN'),('overflow',b'1e9999'),('surrogate',b'"\\ud800"'),('invalidUTF8',b'"\xff"'),('trailing',b'{}{}'),('null root',b'null'),('array root',b'[]')]:refuse(name,bodies=[body])
for name,edit in [('slot one',lambda p:p.update(slot_index=1)),('slot bool',lambda p:p.update(slot_index=False)),('URL mismatch',lambda p:p.update(url='https://owned.invalid/')),('source bytehash',lambda p:p.update(complete_entity_SHA256='0'*64)),('bytecount bool',lambda p:p.update(complete_entity_bytes=False)),('clock naive',lambda p:p.update(started_utc='2026-10-22T00:00:00')),('calls bool',lambda p:p.update(logical_open_calls=True))]:refuse(name,edit=edit)
io.write(io.BASE+'/metadata_qualification.json',dict(utc=io.now(),status='PASS',positive_negative_unavailable_cases=good,refusals=bad,no_author_message_parent_or_signature_projection=True,no_external_requests=True,bindings={p:io.sha(p)for p in ['tools/E1004_metadata_A.py','tools/E1004_metadata_B.py','tools/E1004_packet_A.py','tools/E1004_packet_B.py','tools/E1004_owned_packets.py','tools/E1004_request.py','tools/E1004_io.py','tools/qualify_E1004_metadata_OP.py']}));print('E1004 independent singleton commit/tree field and source-frame checks PASS:',len(good),len(bad))
