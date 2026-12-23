"""Manually assembled OpenerDirector, separate BaseHandler/minimal response."""
from pathlib import Path
import urllib.request,urllib.error,email.message,hashlib,importlib
ROOT=Path(__file__).resolve().parents[1]
def inspect_problem(spec):
 if type(spec)!=dict or sorted(spec)!=['clients','methods','policies','redirect_codes','variant','version']or spec['version']!='E975_OWNED_REDIRECT_V1'or type(spec['variant'])!=str or spec['variant']not in ['frozen','allowing-canary']:raise ValueError('root')
 allowed={'clients':['E969','E973'],'methods':['GET','HEAD'],'policies':['deny','follow-control'],'redirect_codes':[301,302,303,307,308]}
 for name,permitted in allowed.items():
  seq=spec[name]
  if type(seq)!=list or not seq:raise ValueError('array')
  for i,value in enumerate(seq):
   if type(value)!=type(permitted[0])or value not in permitted or value in seq[:i]:raise ValueError('selector')
 output=[];start='https://owned.invalid/start';target='https://owned.invalid/target'
 for name in spec['clients']:
  mod=importlib.import_module('tools.'+name+'_request');digest=hashlib.sha256()
  with Path(mod.__file__).open('rb')as f:
   while True:
    block=f.read(4093)
    if not block:break
    digest.update(block)
  for verb in spec['methods']:
   for redirect in spec['redirect_codes']:
    for policy in spec['policies']:
     calls=[];bodies=[]
     class Reply:
      def __init__(self,url,status):
       self.url=url;self.code=self.status=status;self.msg='Owned fixture';self.headers=email.message.Message();self.headers['Content-Type']='application/octet-stream';self.reads=0;self.closed=False;self.data=b'OWNED_REDIRECT_BODY'
       if status!=200:self.headers['Location']=target
      def info(self):return self.headers
      def geturl(self):return self.url
      def getcode(self):return self.code
      def read(self,amount=-1):
       self.reads+=1
       if amount<0:result=self.data;self.data=b''
       else:result=self.data[:amount];self.data=self.data[amount:]
       return result
      def close(self):self.closed=True
     class Transport(urllib.request.BaseHandler):
      def https_open(self,request):
       if request.full_url not in [start,target]or request.get_method()not in ['GET','HEAD']or len(calls)>=2:raise ValueError('outside virtual fixture')
       calls.append({'URL':request.full_url,'method':request.get_method()});reply=Reply(request.full_url,redirect if request.full_url==start else 200);bodies.append(reply);return reply
     cls=mod.NoRedirect if policy=='deny'and spec['variant']=='frozen'else urllib.request.HTTPRedirectHandler
     director=urllib.request.OpenerDirector()
     for h in [urllib.request.ProxyHandler({}),Transport(),urllib.request.HTTPDefaultErrorHandler(),cls(),urllib.request.HTTPErrorProcessor()]:director.add_handler(h)
     assert not any(isinstance(h,(urllib.request.HTTPSHandler,urllib.request.HTTPHandler))for h in director.handlers)
     try:reply=director.open(urllib.request.Request(start,method=verb));result='RETURN';status=reply.getcode();reply.close()
     except urllib.error.HTTPError as err:result='ERROR';status=err.code;err.close()
     read_counts=[x.reads for x in bodies];closed=[x.closed for x in bodies]
     valid=bool(calls and calls[0]=={'URL':start,'method':verb}and all(closed))
     if policy=='deny':valid=valid and result=='ERROR'and status==redirect and len(calls)==1 and read_counts==[0]
     else:valid=valid and result=='RETURN'and status==200 and len(calls)==2 and calls[1]['URL']==target and read_counts[0]>0 and read_counts[1]==0
     output.append({'client':name,'client_source_SHA256':digest.hexdigest(),'initial_method':verb,'redirect_status':redirect,'policy':policy,'effective_handler':cls.__name__,'outcome':result,'status':status,'transport_hits':calls,'response_read_calls':read_counts,'response_closed':closed,'pass_check':valid})
 complete=all(sorted(spec[k])==sorted(v)for k,v in allowed.items());passed=0
 for row in output:
  if row['pass_check']:passed+=1
 return {'rows':output,'case_count':len(output),'full_registered_matrix':complete,'variant':spec['variant'],'passed_cases':passed,'prediction_pass':complete and spec['variant']=='frozen'and passed==len(output),'virtual_dispatch_not_wire_or_source_pipeline':True}
