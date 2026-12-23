"""build_opener plus addinfourl/BytesIO virtual HTTPS dispatch."""
from pathlib import Path
import urllib.request,urllib.error,urllib.response,email.message,io,hashlib,importlib
R=Path(__file__).resolve().parents[1]
START='https://owned.invalid/start';TARGET='https://owned.invalid/target'
def inspect_problem(p):
 if type(p)is not dict or set(p)!={'version','clients','methods','redirect_codes','policies','variant'}or p['version']!='E975_OWNED_REDIRECT_V1'or p['variant']not in ['frozen','allowing-canary']:raise ValueError('spec')
 for key,allowed in [('clients',['E969','E973']),('methods',['GET','HEAD']),('redirect_codes',[301,302,303,307,308]),('policies',['deny','follow-control'])]:
  seq=p[key]
  if type(seq)is not list or not seq or any(type(x)is not(type(allowed[0]))or x not in allowed for x in seq)or len(set(seq))!=len(seq):raise ValueError('matrix dimension')
 rows=[]
 for client in p['clients']:
  module=importlib.import_module('tools.'+client+'_request');source_hash=hashlib.sha256(Path(module.__file__).read_bytes()).hexdigest()
  for method in p['methods']:
   for code in p['redirect_codes']:
    for policy in p['policies']:
     hits=[];streams=[]
     class Buffer(io.BytesIO):
      def __init__(self):super().__init__(b'OWNED_REDIRECT_BODY');self.read_calls=0
      def read(self,*a):self.read_calls+=1;return super().read(*a)
     class FakeHTTPS(urllib.request.HTTPSHandler):
      def https_open(self,req):
       assert req.full_url in [START,TARGET]and req.get_method()in ['GET','HEAD'];hits.append(dict(URL=req.full_url,method=req.get_method()));assert len(hits)<=2
       headers=email.message.Message();headers['Content-Type']='application/octet-stream';status=code if req.full_url==START else 200
       if status!=200:headers['Location']=TARGET
       b=Buffer();streams.append(b);response=urllib.response.addinfourl(b,headers,req.full_url,status);response.msg='Owned fixture';return response
     factory=module.NoRedirect if policy=='deny'and p['variant']=='frozen'else urllib.request.HTTPRedirectHandler
     opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),FakeHTTPS(),factory());assert not any(type(h)is urllib.request.HTTPSHandler for h in opener.handlers)
     try:response=opener.open(urllib.request.Request(START,method=method));outcome='RETURN';status=response.getcode();response.close()
     except urllib.error.HTTPError as error:outcome='ERROR';status=error.code;error.close()
     reads=[b.read_calls for b in streams];closed=[b.closed for b in streams]
     if policy=='deny':passed=outcome=='ERROR'and status==code and hits==[dict(URL=START,method=method)]and reads==[0]and all(closed)
     else:passed=outcome=='RETURN'and status==200 and len(hits)==2 and hits[0]==dict(URL=START,method=method)and hits[1]['URL']==TARGET and reads[0]>=1 and reads[1]==0 and all(closed)
     rows.append(dict(client=client,client_source_SHA256=source_hash,initial_method=method,redirect_status=code,policy=policy,effective_handler=factory.__name__,outcome=outcome,status=status,transport_hits=hits,response_read_calls=reads,response_closed=closed,pass_check=passed))
 full=set(p['clients'])=={'E969','E973'}and set(p['methods'])=={'GET','HEAD'}and set(p['redirect_codes'])=={301,302,303,307,308}and set(p['policies'])=={'deny','follow-control'}
 return dict(rows=rows,case_count=len(rows),full_registered_matrix=full,variant=p['variant'],passed_cases=sum(row['pass_check']for row in rows),prediction_pass=full and p['variant']=='frozen'and all(row['pass_check']for row in rows),virtual_dispatch_not_wire_or_source_pipeline=True)
