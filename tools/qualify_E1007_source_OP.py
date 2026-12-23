from pathlib import Path
import sys,copy,json,http.client
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1007_io as io
from tools.E1007_headers_A import decide as HA
from tools.E1007_headers_B import decide as HB
from tools.E1007_metadata_A import project as A
from tools.E1007_metadata_B import project as B
from tools.E1007_owned_packets import archive,pair,Opener
from tools.E1007_request import acquire_one
root=io.BASE+'/qualification/source';io.local(root).mkdir(parents=True,exist_ok=False);good=[];bad=[]
headers=[]
for mime in ['application/zip','application/octet-stream','application/x-zip-compressed']:
 headers.append((200,[['Content-Type',mime]],'HEADER_READY'))
for ps,expected in [([['Content-Type','application/json']],'NOT_READY_MIME'),([['Content-Type','application/zip; charset=utf-8']],'NOT_READY_CHARSET'),([['Content-Type','application/zip'],['Content-Length','41943041']],'NOT_READY_LENGTH'),([['Content-Type','application/zip'],['Content-Length','41943040']],'HEADER_READY'),([['Content-Type','application/zip'],['Content-Length','1'],['content-length','1']],'NOT_READY_HEADER_DUPLICATE'),([['Content-Type','application/zip'],['Content-Encoding','gzip']],'NOT_READY_ENCODING'),([['Content-Type','application/zip'],['Transfer-Encoding','chunked']],'HEADER_READY'),([['Content-Type','application/zip'],['Transfer-Encoding','chunked'],['Content-Length','1']],'NOT_READY_LENGTH')]:headers.append((200,ps,expected))
for status,ps,expected in headers:assert HA(status,ps)==HB(status,ps)and HA(status,ps)['status']==expected
def check(name,bodies=None,expected=True,options=None,error_slot=None,pin_edit=None):
 ps,pins=pair(root+'/'+name,bodies,error_slot,options)
 if pin_edit:pin_edit(pins)
 a,ar=A(ps,pins);b,br=B(ps,pins);assert a==b and ar==br and a['prediction_pass']is expected;good.append(name);return a
check('positive');check('empty_complete',[archive([]),archive([])])
check('wrong_size',expected=False,pin_edit=lambda p:p[0].update(bytes=1));check('wrong_oid',expected=False,pin_edit=lambda p:p[1].update(blob_SHA1='0'*40))
for slot in range(2):check('unavailable_'+str(slot),expected=None,error_slot=slot)
check('HTTP404',expected=None,options={0:dict(status=404)})
check('URL_mismatch',expected=None,options={0:dict(url='https://owned.invalid/')})
check('length_mismatch',expected=None,options={0:dict(pairs=[['Content-Type','application/zip'],['Content-Length','1']])})
check('partial_read',expected=None,options={0:dict(read_error=http.client.IncompleteRead(b'PK',100))})
def refuse(name,edit):
 ps,pins=pair(root+'/'+name);v=io.read(ps[0]);edit(v);io.local(ps[0]).write_text(json.dumps(v)+'\n')
 for f in [A,B]:
  try:f(ps,pins)
  except(ValueError,TypeError,KeyError,UnicodeError,OverflowError):pass
  else:raise AssertionError(name)
 bad.append(name)
for name,edit in [('slotbool',lambda v:v.update(slot_index=False)),('hash',lambda v:v.update(complete_entity_SHA256='0'*64)),('bytebool',lambda v:v.update(complete_entity_bytes=True)),('callsbool',lambda v:v.update(logical_open_calls=True))]:refuse(name,edit)
# One actual owned over-cap read tests the enlarged bound, preserving its exact prefix.
out=root+'/body_overflow';io.local(out).mkdir();o=Opener(b'X'*(40*2**20+1),pairs=[['Content-Type','application/zip']]);p=acquire_one(0,out+'/0',o);assert p['source_status']=='PARTIAL_ENTITY_OVER_CAP'and p['partial_entity_bytes']==40*2**20+1 and o.calls==1
from tools.E1007_packet_A import packet as PA
from tools.E1007_packet_B import packet as PB
assert PA(out+'/0/packet.json',0)==PB(out+'/0/packet.json',0)and PA(out+'/0/packet.json',0)[0]is None
out=root+'/header_overflow';io.local(out).mkdir();o=Opener(b'never read',pairs=[['Content-Type','application/zip'],['X-Owned','X'*(2**20+1)]]);p=acquire_one(0,out+'/0',o);assert p['source_status']=='HEADER_REPRESENTATION_OVER_CAP'and io.local(out+'/0/headers.bin').stat().st_size>2**20 and p['complete_entity_bytes']is None
paths=['tools/E1007_request.py','tools/E1007_packet_A.py','tools/E1007_packet_B.py','tools/E1007_headers_A.py','tools/E1007_headers_B.py','tools/E1007_metadata_A.py','tools/E1007_metadata_B.py','tools/E1007_owned_packets.py','tools/qualify_E1007_source_OP.py']
io.write(io.BASE+'/source_qualification.json',dict(utc=io.now(),status='PASS',cases=good,refusals=bad,header_cases=len(headers),owned_overflow_bytes_preserved=True,actual_external_calls=0,bindings={p:io.sha(p)for p in paths}));print('E1007 binary header/source/byte-identity qualifiers PASS')
