from pathlib import Path
import sys,copy,http.client
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1036_io as io
from tools.E1036_owned import packet,GOOD,Opener,make_zip,archive
from tools.E1036_packet import load
from tools.E1036_directory_A import measure as DA
from tools.E1036_directory_B import measure as DB
from tools.E1036_driver import run
from tools.E1036_request_controller import launch
from tools.E1036_request import URL,HEADERS,NoRedirect
def main():
 root=io.BASE+'/qualification/v1';io.local(root).mkdir(parents=True,exist_ok=False);checks=[]
 d=io.read(io.BASE+'/directory_qualification.json');assert d['status']=='PASS';io.guard('OP_E1036_directory_qualification_v1')
 for p,h in d['bindings'].items():assert io.sha(p)==h
 checks.append('fresh_inherited_directory_qualification_PASS')
 assert io.read(io.SPEC)['url']==URL and io.read(io.SPEC)['request_headers']==HEADERS and io.read(io.SPEC)['method']=='GET';checks.append('exact_registered_source_request_constants')
 cases=[('positive',{},'COMPLETE_BODY'),('transport',dict(transport=True),'TRANSPORT_ERROR'),('close',dict(close_error=True),'CLOSE_ERROR'),('header_overcap',dict(header_overcap=True,poison_read=True),'PARTIAL_HEADERS_OVER_CAP'),('status',dict(status=503,poison_read=True),'HEADER_REFUSAL'),('redirect_HTTPError',dict(status=302,HTTPError=True,poison_read=True),'HEADER_REFUSAL'),('URL_mismatch',dict(url=URL+'x',poison_read=True),'HEADER_REFUSAL'),('declared_overcap',dict(headers=[['Content-Type','application/zip'],['Content-Length',str(12*2**20+1)]],poison_read=True),'HEADER_REFUSAL'),('duplicate',dict(headers=[['Content-Type','application/zip'],['content-type','application/zip']],poison_read=True),'HEADER_REFUSAL'),('nonASCII_length',dict(headers=[['Content-Type','application/zip'],['Content-Length','١']],poison_read=True),'HEADER_REFUSAL'),('gzip',dict(headers=[['Content-Type','application/zip'],['Content-Encoding','gzip']],poison_read=True),'HEADER_REFUSAL'),('length_TE',dict(headers=[['Content-Type','application/zip'],['Content-Length','5'],['Transfer-Encoding','chunked']],poison_read=True),'HEADER_REFUSAL'),('bad_charset',dict(headers=[['Content-Type','application/zip; charset=latin1']],poison_read=True),'HEADER_REFUSAL'),('chunked',dict(headers=[['Content-Type','application/zip'],['Transfer-Encoding','chunked']]),'COMPLETE_BODY'),('length_match',dict(headers=[['Content-Type','application/zip'],['Content-Length',' \t'+str(len(GOOD))+'\t ']]),'COMPLETE_BODY'),('length_mismatch',dict(headers=[['Content-Type','application/zip'],['Content-Length',str(len(GOOD)+1)]]),'PARTIAL_BODY'),('body_overcap',dict(body='x'*(12*2**20+1)),'PARTIAL_BODY'),('exact_body_cap',dict(body='x'*(12*2**20)),'COMPLETE_BODY'),('incomplete',dict(incomplete=True,chunk_size=5),'PARTIAL_BODY'),('read_error',dict(read_error=True,chunk_size=5),'PARTIAL_BODY'),('deadline',dict(deadline=True),'PARTIAL_BODY')]

 cases.extend([('absent_MIME_ZIP',dict(headers=[]),'COMPLETE_BODY'),('explicit_HTML_refused',dict(headers=[['Content-Type','text/html']],poison_read=True),'HEADER_REFUSAL'),('absent_MIME_nonZIP',dict(headers=[],body=b'OWNED not ZIP'),'COMPLETE_BODY')])
 for name,c,status in cases:
  path,p=packet(root+'/capture_'+name,c);assert load(path)==p and p['source_status']==status;checks.append('capture_'+name)
 assert NoRedirect().redirect_request(None,None,302,'owned',None,'https://example.invalid/') is None;checks.append('redirect_handler_returns_no_request')
 original=io.read(root+'/capture_positive/packet.json')
 for name,fn in [('bool_pid',lambda p:p.update(creator_pid=True)),('bool_read_count',lambda p:p.update(entity_read_calls=True)),('hash',lambda p:p.update(entity_SHA256='0'*64)),('method',lambda p:p.update(method='HEAD')),('URL',lambda p:p.update(url=URL+'x')),('clock',lambda p:p.update(finished_utc='1900-01-01T00:00:00Z'))]:
  folder=root+'/bad_'+name;io.local(folder).mkdir();p=copy.deepcopy(original)
  for src in io.local(root+'/capture_positive').iterdir():
   if src.name!='packet.json':io.local(folder+'/'+src.name).open('xb').write(src.read_bytes())
  fn(p);path=folder+'/packet.json';io.write(path,p)
  try:load(path);raise RuntimeError('bad packet accepted')
  except (AssertionError,ValueError):pass
  checks.append('packet_'+name+'_refused')
 # All bodies below are OWNED ZIPs, never the actual dataset.
 for variant,expected in [('positive',True),('nested',True),('missing',False),('extra',False),('duplicate',False)]:
  raw=make_zip(variant);m,t=DA(raw);assert (m,t)==DB(raw) and t['primary'] is expected;checks.append('directory_'+variant)
 import struct,zipfile
 raw=bytearray(make_zip());cd=raw.index(b'PK\x01\x02');raw[cd+5]=3;struct.pack_into('<I',raw,cd+38,0o120777<<16);m,t=DA(bytes(raw));assert (m,t)==DB(bytes(raw)) and t['conditions']['file_metadata_eligible'] is False and t['primary'] is False;checks.append('directory_symlink_refuses_file_eligibility')
 raw=bytearray(make_zip());cd=raw.index(b'PK\x01\x02');struct.pack_into('<H',raw,cd+10,99);m,t=DA(bytes(raw));assert (m,t)==DB(bytes(raw)) and t['conditions']['file_metadata_eligible'] is False;checks.append('unsupported_compression_not_admitted')
 raw=bytearray(make_zip());offset=30+struct.unpack_from('<H',raw,26)[0]+struct.unpack_from('<H',raw,28)[0];raw[offset]^=1;m,t=DA(bytes(raw));assert (m,t)==DB(bytes(raw)) and t['primary'] is True and m['reported_member_CRCs_not_verified'];checks.append('corrupt_payload_directory_pass_is_not_integrity')
 base=make_zip();saved={name:getattr(zipfile.ZipFile,name)for name in ['open','read','testzip','extract','extractall']}
 def poison(*args,**kwargs):raise AssertionError('owned poison: member payload operation forbidden')
 try:
  for name in saved:setattr(zipfile.ZipFile,name,poison)
  assert DA(base)==DB(base)
 finally:
  for name,value in saved.items():setattr(zipfile.ZipFile,name,value)
 checks.append('member_open_read_CRC_test_and_extraction_poison_not_called')
 for f in [DA,DB]:
  try:f(archive(['owned'+str(i)for i in range(4097)]));raise RuntimeError('entry cap accepted')
  except ValueError:pass
 checks.append('entry_cap_refuses_whole_directory_no_prefix')
 for variant,c,expected in [('positive',{},True),('negative',dict(body=make_zip('extra')),False),('unavailable',dict(status=503,poison_read=True),None),('invalid_ZIP',dict(body=b'OWNED non-ZIP'),None)]:
  folder=root+'/pipeline_'+variant;io.local(folder).mkdir();source,_=packet(folder+'/raw',c);cp=folder+'/config.json';io.write(cp,dict(source=source));a=run(cp,folder+'/run',True);io.write(folder+'/audit.json',a);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is expected and a['complete_ledgers_identical']is True;checks.append(variant+'_complete_pipeline')

 for variant,c,expected in [('absent_MIME_ZIP',dict(headers=[]),True),('absent_MIME_nonZIP',dict(headers=[],body=b'OWNED not ZIP'),None),('byte0_signature',dict(body=b'X'+GOOD),None)]:
  folder=root+'/pipeline_'+variant;io.local(folder).mkdir();source,_=packet(folder+'/raw',c);cp=folder+'/config.json';io.write(cp,dict(source=source));a=run(cp,folder+'/run',True);io.write(folder+'/audit.json',a);assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['prediction_pass']is expected and a['complete_ledgers_identical']is True;checks.append(variant+'_prospective_gate_complete_pipeline')
 for role in ['A','B']:
  for fault in ['failure','missing','deadline','disagreement','ledger_missing','ledger_mutation','ledger_truncation','input_mutation']:
   folder=root+'/'+role+'_'+fault;io.local(folder).mkdir();source,_=packet(folder+'/raw');cp=folder+'/config.json';io.write(cp,dict(source=source,faults={role:fault}));a=run(cp,folder+'/run',True);io.write(folder+'/audit.json',a);assert a['prediction_pass']is None and a['all_owned_children_ended']and a['P0']!='PASS_SCOPED_PROVENANCE';checks.append(role+'_'+fault)
 for name,c,timeout,expected in [('success',{},10,0),('failure',dict(failure=True),10,17),('timeout',dict(deadline=True),.1,17)]:
  folder=root+'/controller_'+name;io.local(folder).mkdir();raw=folder+'/raw';io.local(raw).mkdir();config=folder+'/owned_config.json';io.write(config,c);terminal=folder+'/terminal.json';code=launch(raw,terminal,[sys.executable,'-B','-X','utf8',str(R/'tools/E1036_owned_request_child.py'),config,raw],timeout);t=io.read(terminal);assert code==expected and t['child_ended'] and t['timeout']==(name=='timeout')
  if name=='success':assert load(raw+'/packet.json')['creator_pid']==t['child_pid']
  else:assert not io.local(raw+'/packet.json').exists()
  checks.append('owned_controller_'+name)
 assert not io.local(io.BASE+'/raw').exists() and not io.local(io.BASE+'/tool_intent.json').exists();paths=[p.relative_to(R).as_posix()for p in(R/'tools').glob('*E1036*.py')]+['tools/E1010_process_tree_v2.py','tools/E1007_zip_A.py','tools/E1007_zip_B.py',io.BASE+'/directory_qualification.json'];io.write('data/metadata/E1036_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,actual_GET_calls=0,bindings={p:io.sha(p)for p in paths}));print('E1036 owned opaque capture/partial/EOF/header/directory/filename/full-ledger/controller/process qualification PASS; no actual bundle GET or member read.')
if __name__=='__main__':main()
