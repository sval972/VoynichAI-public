import json,hashlib,base64
from tools import E1006_io as io
from tools.E1006_request import acquire_one
from tools.E1003_owned_packets import Opener
def document(raw=b'Owned permission notice\n'):
 s=io.read(io.SOURCE);h=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest();n='LICENSE'
 return dict(name=n,path=n,type='file',sha=h,size=len(raw),url=s['contents_prefix']+n+'?ref='+s['commit'],git_url=s['git_prefix']+'blobs/'+h,encoding='base64',content=base64.b64encode(raw).decode('ascii'),unused='Owned unselected metadata')
def defaults():return [document()]
def pair(root,values=None,bodies=None,error_slot=None,status_slot=None):
 assert io.local(root).is_relative_to(io.local(io.BASE+'/qualification'));io.local(root).mkdir(parents=True,exist_ok=False);values=defaults()if values is None else values
 body=bodies[0]if bodies is not None else json.dumps(values[0],ensure_ascii=False,separators=(',',':')).encode('utf8');opener=Opener(body,404 if status_slot==0 else 200,error_slot==0);acquire_one(0,root+'/0',opener);assert opener.calls==1;return [root+'/0/packet.json']
