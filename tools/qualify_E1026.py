from pathlib import Path
import sys,copy,urllib.error
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1026_io as io
from tools.E1026_owned_capture import packet,Opener,URL
from tools.E1026_request import acquire,NoRedirect
from tools.E1026_headers_A import project as A
from tools.E1026_headers_B import project as B
from tools.E1026_driver import run
def main():
 root=io.BASE+'/qualification/v1';io.local(root).mkdir(parents=True,exist_ok=False);checks=[]
 cases=[('html',[['Content-Type','text/html']],200,True),('quoted',[['cOnTeNt-TyPe',' Text/HTML ; charset = "UTF-8" ']],200,True),('charset',[['Content-Type','text/html;charset=latin1']],200,False),('binary',[['Content-Type','application/octet-stream']],200,False),('redirect',[['Content-Type','text/html'],['Location','https://owned.invalid/next']],302,False),('http_error',[['Content-Type','text/plain']],403,False),('missing',[],200,None),('duplicate',[['Content-Type','text/html'],['content-type','text/html']],200,None),('max_length',[['Content-Type','text/html'],['Content-Length','2097152']],200,True),('big_length',[['Content-Type','text/html'],['Content-Length','2097153']],200,False),('OWS_length',[['Content-Type','text/html'],['Content-Length',' \t123 \t']],200,True),('bad_length',[['Content-Type','text/html'],['Content-Length','１２']],200,None),('gzip',[['Content-Type','text/html'],['Content-Encoding','gzip']],200,False),('chunked',[['Content-Type','text/html'],['Transfer-Encoding','chunked']],200,True),('ambiguous_frame',[['Content-Type','text/html'],['Transfer-Encoding','chunked'],['Content-Length','1']],200,False),('bad_transfer',[['Content-Type','text/html'],['Transfer-Encoding','identity']],200,False),('limit_pairs',[['Content-Type','text/html']]+[['X-Owned','x']]*511,200,True),('over_pairs',[['Content-Type','text/html']]+[['X-Owned','x']]*512,200,None),('bad_status',[['Content-Type','text/html']],600,None),('bad_header',[['Content-Type','text/html'],['Bad Name','x']],200,None),('bad_value',[['Content-Type','text/html'],['X-Owned','x\r\ny']],200,None),('long_value',[['Content-Type','text/html'],['X-Owned','x'*8193]],200,None)]
 for name,headers,status,want in cases:
  path,p=packet(root+'/'+name,dict(headers=headers,status=status));a=A(path);assert a==B(path) and a['primary'] is want and p['entity_read_calls']==p['entity_retained_bytes']==0;checks.append(name)
 for name,config in [('transport',dict(transport=True)),('close',dict(headers=[['Content-Type','text/html']],status=200,close_error=True)),('oversize',dict(oversize=True,status=200)),('url_mismatch',dict(url='http://owned.invalid/',status=200))]:
  path,p=packet(root+'/'+name,config);a=A(path);assert a==B(path) and a['primary'] is None;checks.append(name)
 class HTTPErrorOpener(Opener):
  def open(self,req,timeout):
   super().open(req,timeout);raise urllib.error.HTTPError(URL,403,'OWNED error',self.response.headers,self.response)
 folder=root+'/HTTPError';io.local(folder).mkdir();o=HTTPErrorOpener(dict(headers=[['Content-Type','text/plain']],status=403));p=acquire(folder,o);assert o.response.read_calls==0 and o.response.closed and p['response_status']==403 and A(folder+'/packet.json')==B(folder+'/packet.json');checks.append('HTTPError_headers_close_without_read')
 assert NoRedirect().redirect_request(None,None,302,'owned',{},'https://owned.invalid/') is None;checks.append('no_redirect_request')
 for mutation in ['bool_pid','bool_status','wrong_url','hash_change','missing_header','body_marker']:
  folder=root+'/packet_'+mutation;path,p=packet(folder,dict(headers=[['Content-Type','text/html']],status=200));changed=copy.deepcopy(p)
  if mutation=='bool_pid':changed['creator_pid']=True
  elif mutation=='bool_status':changed['response_status']=True
  elif mutation=='wrong_url':changed['url']='http://owned.invalid/'
  elif mutation=='hash_change':changed['complete_header_SHA256']='0'*64
  elif mutation=='missing_header':io.local(folder+'/headers.bin').unlink()
  else:io.local(folder+'/entity.bin').open('xb').write(b'OWNED forbidden body marker')
  altered=folder+'/altered_packet.json';io.write(altered,changed)
  for fn in [A,B]:
   try:fn(altered);raise RuntimeError('bad packet accepted')
   except (ValueError,OSError):pass
  checks.append(mutation)
 for role in ['A','B']:
  for fault in ['failure','missing','deadline','disagreement','ledger_missing','ledger_mutation','ledger_truncation','input_mutation']:
   folder=root+'/process_'+role+'_'+fault;path,p=packet(folder,dict(headers=[['Content-Type','text/html']],status=200));config=folder+'/config.json';io.write(config,dict(source=path,faults={role:fault}));a=run(config,folder+'/run',True);io.write(folder+'/audit.json',a);assert a['prediction_pass'] is None and a['all_owned_children_ended'];checks.append(role+'_'+fault)
 path=root+'/html/packet.json';config=root+'/positive_config.json';io.write(config,dict(source=path));a=run(config,root+'/positive_run',True);io.write(root+'/positive_audit.json',a);assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['prediction_pass'] is True and a['complete_ledgers_identical'] is True
 paths=[p.relative_to(R).as_posix() for p in(R/'tools').glob('*E1026*.py')];io.write('data/metadata/E1026_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,actual_HEAD_calls=0,poison_response_read_calls=0,bindings={p:io.sha(p) for p in paths}));print('E1026 no-body HEAD capture/HTTPError/packet/header-hint/process qualification PASS; no actual request.')
if __name__=='__main__':main()
