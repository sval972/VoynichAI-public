from pathlib import Path
from io import BytesIO
from http.client import HTTPResponse
import copy,hashlib
from tools import E887_io as io
BODY=b'SYNTHETIC_OPAQUE_WEIGHT_BYTES_NOT_LOADED\x00\xff'
class Socket:
 def __init__(self,raw):self.raw=raw
 def makefile(self,mode):return BytesIO(self.raw)
class FixtureOpener:
 def __init__(self,inputs):self.inputs=inputs;self.index=0
 def open(self,request,timeout):
  variant=self.inputs['variant'];url=request.full_url;body=BODY;status=200;items=[('Content-Type','application/octet-stream'),('Content-Length',str(len(body)))];i=self.index;self.index+=1
  if variant=='network_error':raise OSError('SYNTHETIC_NO_EXTERNAL_REQUEST')
  if variant in ['redirect','new_host_redirect','bad_host','cycle','redirect_limit']:
   if i==0 or variant=='redirect_limit':
    status=302;body=b'SYNTHETIC_REDIRECT';location='https://cas-bridge.xethub.hf.co/SYNTHETIC_WEIGHT?SYNTHETIC_SIGNED_VALUE=not_a_credential' if variant=='redirect' else 'https://us.aws.cdn.hf.co/SYNTHETIC_WEIGHT?SYNTHETIC_SIGNED_VALUE=not_a_credential' if variant=='new_host_redirect' else 'https://SYNTHETIC.invalid/weight' if variant=='bad_host' else self.inputs['reg']['URL'] if variant=='cycle' else 'https://huggingface.co/SYNTHETIC_HOP_'+str(i)
    items=[('Content-Type','text/plain'),('Content-Length',str(len(body))),('Location',location)]
  elif variant=='error_status':status=403;body=b'SYNTHETIC_FORBIDDEN';items=[('Content-Type','text/plain'),('Content-Length',str(len(body)))]
  elif variant=='short':body=body[:-1]
  elif variant=='overcap':body=body+b'X';items=[('Content-Type','application/octet-stream')]
  elif variant=='wrong_media':items=[('Content-Type','text/html'),('Content-Length',str(len(body)))]
  elif variant=='duplicate_length':items.append(('Content-Length',str(len(body))))
  elif variant=='gzip':items.append(('Content-Encoding','gzip'))
  elif variant=='wrong_length':items[1]=('Content-Length','999')
  packet=('HTTP/1.1 '+str(status)+' SYNTHETIC\r\n'+''.join(k+': '+v+'\r\n' for k,v in items)+'\r\n').encode('ascii')+body;response=HTTPResponse(Socket(packet));response.begin();response.geturl=lambda:url;return response
def opener(inputs):return FixtureOpener(inputs)
def make(folder,variant='good'):
 io.local(folder).mkdir();reg=copy.deepcopy(io.read(io.REG));reg.update(expected_bytes=len(BODY),expected_SHA256=hashlib.sha256(BODY).hexdigest())
 if variant=='wrong_expected_hash':reg['expected_SHA256']='0'*64
 return dict(reg=reg,variant=variant,raw=folder+'/raw',SYNTHETIC_NO_NETWORK=True)
