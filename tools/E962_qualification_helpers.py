"""Owned source stubs only. These never construct a network opener."""
from pathlib import Path
import sys,email.message,urllib.error,http.client
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E962_io as io
from tools.E962_request import acquire,URL,HEADERS
Q=io.BASE+'/qualification'
TEXT='Borg cipher\r\n<a href="key.txt">key</a> <a href="trans.txt">transcription</a> <a href="answer.txt">answer</a>\n'
class Response:
 def __init__(self,c):
  self.c=c;self.reads=[];self.closed=False;self.headers=email.message.Message()
  for k,v in c.get('headers',[['Content-Type','text/html; charset=utf-8']]):self.headers[k]=v
 def getcode(self):return self.c.get('status',200)
 def geturl(self):return self.c.get('url',URL)
 def read(self,n):
  self.reads.append(n);assert n==2**20+1
  b=bytes.fromhex(self.c['hex'])if 'hex'in self.c else self.c.get('text',TEXT).encode(self.c.get('encoding','utf8'))
  if self.c.get('read_error')=='partial':raise http.client.IncompleteRead(b[:3],9)
  if self.c.get('read_error')=='timeout':raise TimeoutError('owned timeout')
  return b[:n]
 def close(self):
  self.closed=True
  if self.c.get('close_error'):raise OSError('owned close error')
class Opener:
 def __init__(self,c):self.c=c;self.calls=[];self.response=Response(c)
 def open(self,req,timeout):
  self.calls.append([req.full_url,req.get_method(),timeout]);assert req.full_url==URL and req.get_method()=='GET'and timeout==10
  actual={k.lower():v for k,v in req.header_items()};assert actual=={k.lower():v for k,v in HEADERS}
  if self.c.get('transport'):raise urllib.error.URLError('owned transport refusal')
  return self.response
def packet(folder,c=None):
 io.local(folder).mkdir(parents=True,exist_ok=False);op=Opener(c or {});p=acquire(folder,op);assert len(op.calls)==1
 return folder+'/packet.json',p,op
def decisions(assessable=True,triad=True):
 return dict(assessable=assessable,claims=[dict(field=f,scope='CURRENT_BORG_CONTROL',literal='href="'+v+'.txt"',interpretation='Owned fixture role, not resource contents.',confidence='HIGH')for f,v in [('KEY_POINTER','key'),('TRANSCRIPTION_POINTER','trans'),('ANSWER_POINTER','answer')]]if triad else[],observations=['Owned synthetic annotation.'],inferences=[],unknowns=[]if assessable else['Owned unavailable or unassessable source.'],public_native_text_example_observed=False)
def reading(audit,folder,d):
 """Explicit surrogate, never a claim that an original human reading occurred."""
 a=io.read(audit);assert a['window_ready'];io.local(folder).mkdir();projection=folder+'/projection.json';io.write(projection,dict(owned_surrogate=True,projection=a['metadata']['projection']));n=len(io.local(projection).read_bytes().decode('utf8'));intent=folder+'/intent.json';ret=folder+'/return.json';io.write(intent,dict(window_audit_SHA256=io.sha(audit),projection_path=projection,projection_SHA256=io.sha(projection),projection_scalars=n,source_window_scalars=a['metadata']['projection']['window_scalars'],one_common_window=True,original_once=True,owned_surrogate_not_human_reading=True));io.write(ret,dict(status='COMPLETE_WINDOW',original_once=True,intent_SHA256=io.sha(intent),projection_SHA256=io.sha(projection),projection_scalars=n,source_window_scalars=a['metadata']['projection']['window_scalars'],owned_surrogate_not_human_reading=True));dp=folder+'/decisions.json';io.write(dp,d);stem=folder+'/claim';static=folder+'/claim_entry.json';io.write(static,dict(window_audit_path=audit,reading_intent_path=intent,reading_return_path=ret,decisions_path=dp,ledger_path=stem+'_ledger.json',runtime_config_path=stem+'_runtime.json',out=stem+'_actors',dest=stem+'_final.json'));return static
