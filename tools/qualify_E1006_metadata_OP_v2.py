from pathlib import Path
import sys,json,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1006_io as io
from tools.E1006_metadata_A import project as A
from tools.E1006_metadata_B import project as B
from tools.E1006_owned_packets import document,pair
root=io.BASE+'/qualification/metadata_v2';io.local(root).mkdir(parents=True,exist_ok=False);good=[];bad=[]
def check(name,values=None,expected=True,**kw):
 ps=pair(root+'/'+name,values=values,**kw);a=A(ps);b=B(ps);assert a==b and a['prediction_pass']is expected;assert 'Owned unselected metadata'not in json.dumps(a);good.append(name);return a
for n in range(65):
 raw=b'X'*n;a=check('remainder_'+str(n),[document(raw)],bool(raw));assert a['document']['UTF8_document'].encode()==raw
for name,raw in [('Unicode','é界\ufeff\r\nA\rB\n'.encode()),('BOM','\ufeffnotice'.encode()),('scalarcap',b'X'*4096),('bytecap',('😀'*4096).encode())]:check(name,[document(raw)])
v=document();v['content']=' \t\r\n'+v['content']+'\n';check('whitespace',[v])
check('transport',expected=None,error_slot=0);check('status',expected=None,status_slot=0)
def refuse(name,values=None,bodies=None,edit=None):
 ps=pair(root+'/'+name,values=values,bodies=bodies)
 if edit:
  v=io.read(ps[0]);edit(v);io.local(ps[0]).write_text(json.dumps(v)+'\n',encoding='utf8')
 for f in [A,B]:
  try:f(ps)
  except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError):pass
  else:raise AssertionError(name)
 bad.append(name)
for name,raw in [('invalidUTF8',b'\xff'),('embedded_zero',b'X\0Y'),('scalarover',b'X'*4097),('byteover',('😀'*4096+'X').encode())]:refuse(name,[document(raw)])
for field,value in [('sha','0'*40),('sha','A'*40),('sha',True),('size',True),('size',-1),('size',24),('size',16385),('path','sub/LICENSE'),('name','..'),('name','LICENSE\0'),('name','é'),('name','x'*129),('type','symlink'),('git_url','https://owned.invalid/'),('url','https://owned.invalid/'),('encoding','utf8'),('content',None)]:
 v=document();v[field]=value;refuse('field_'+str(len(bad)),[v])
for content in ['A','===A','AAAA====','AB==','AAB=','AA==AAAA','AA=','AA\u00a0==','AA-=', '\\n']:
 v=document(b'\0');v['content']=content;refuse('base64_'+str(len(bad)),[v])
for body in [b'{"x":1,"x":2}',b'NaN',b'1e9999',b'"\\ud800"',b'"\xff"',b'{}{}',b'null',b'[]']:refuse('JSON_'+str(len(bad)),bodies=[body])
for name,edit in [('slot',lambda p:p.update(slot_index=1)),('slotbool',lambda p:p.update(slot_index=False)),('hash',lambda p:p.update(complete_entity_SHA256='0'*64)),('lengthbool',lambda p:p.update(complete_entity_bytes=False)),('callsbool',lambda p:p.update(logical_open_calls=True))]:refuse(name,edit=edit)
paths=['tools/E1006_metadata_A.py','tools/E1006_metadata_B.py','tools/E1006_packet_A.py','tools/E1006_packet_B.py','tools/E1006_owned_packets.py','tools/qualify_E1006_metadata_OP_v2.py']
io.write(io.BASE+'/metadata_qualification.json',dict(utc=io.now(),status='PASS',cases=good,refusals=bad,no_actual_source=True,bindings={p:io.sha(p)for p in paths}));print('E1006 document qualifiers PASS',len(good),len(bad))
