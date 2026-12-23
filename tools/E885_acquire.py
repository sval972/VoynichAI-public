from urllib.request import Request,build_opener,HTTPRedirectHandler,ProxyHandler
from urllib.error import HTTPError
from tools import E885_io as io
from tools.E885_transport import admit,next_url,headers,retain
from src.corpus.http_entity_retention import EntityRead1
class NoRedirect(HTTPRedirectHandler):
 def redirect_request(self,*args,**kwargs):return None
def execute(reg,out,raw,opener=None):
 opener=build_opener(ProxyHandler({}),NoRedirect()) if opener is None else opener
 current=reg['URL'];seen=[];hops=[];diagnostic=None
 for index in range(reg['redirect_cap']+1):
  safe=admit(current,reg);seen.append(current);prefix=raw+f'/{index:02}';start=io.now();hop=dict(index=index,started_utc=start,url=safe,status=None,body=None,headers_path=None,headers_SHA256=None,diagnostic=None,next_URL_SHA256=None)
  try:
   request=Request(current,headers=reg['headers'],method='GET')
   try:response=opener.open(request,timeout=60)
   except HTTPError as error:response=error
   with response:
    if response.geturl()!=current:raise ValueError('UNEXPECTED_AUTO_REDIRECT')
    status=response.status
    if type(status)is not int:raise ValueError('STATUS_TYPE')
    hop['status']=status;items=list(response.headers.items());hp=prefix+'_headers.json'
    io.write(hp,dict(URL=current,headers=items,status=status));hop.update(headers_path=hp,headers_SHA256=io.sha(hp));parsed=headers(items,reg)
    eligible=status==200 and parsed['media']in reg['accepted_media'];cap=reg['expected_bytes'] if eligible else reg['small_entity_cap']
    if eligible and parsed['content_length']not in [None,reg['expected_bytes']]:raise ValueError('FINAL_DECLARED_LENGTH_CHANGED')
    reader=EntityRead1(response);transfer=retain(reader,prefix+'_entity.bin',cap,parsed['content_length']);ep=prefix+'_errors.json';io.write(ep,dict(graphs=reader.graphs));hop['body']=transfer;hop['errors_path']=ep;hop['errors_SHA256']=io.sha(ep)
    hop['parsed']={k:v for k,v in parsed.items() if k!='location'}
    if not transfer['complete']:raise ValueError('TRANSFER_NOT_COMPLETE')
    if status in [301,302,303,307,308]:
     candidate=next_url(current,parsed['location'],seen,reg);hop['next_URL_SHA256']=admit(candidate,reg)['URL_SHA256'];current=candidate
    elif eligible:break
    else:raise ValueError('FINAL_STATUS_OR_MEDIA_REFUSED')
  except Exception as error:
   ep=prefix+'_outer_error.json';io.write(ep,dict(type=type(error).__name__,message= str(error)[:32768]));hop['diagnostic']=dict(type=type(error).__name__,raw_path=ep,SHA256=io.sha(ep));diagnostic='ACQUISITION_REFUSED';break
  finally:hop['finished_utc']=io.now();hops.append(hop)
 else:diagnostic='REDIRECT_LIMIT'
 last=hops[-1] if hops else None;body=None if last is None else last['body'];ready=bool(diagnostic is None and last['status']==200 and body is not None and body['complete'] and body['retained_bytes']==reg['expected_bytes'] and body['SHA256']==reg['expected_SHA256'])
 return dict(hops=hops,diagnostic=diagnostic,producer_identity_ready=ready,raw_root=raw,request_attempts=len(hops),no_automatic_redirect_retry_credentials_proxy=True,no_deserialization_target_import_model_images_native=True)
