from pathlib import Path
import sys,copy,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E973_io as io
from tools.E973_headers_A import decide as HA
from tools.E973_headers_B import decide as HB
from tools.E973_catalogue_A import normalize as A,inspect_packet as PA
from tools.E973_catalogue_B import normalize as B,inspect_packet as PB
from tools.E973_qualification_helpers import catalogue,packet,Q,URL
from tools.E973_driver import run
from tools.E918_controller import pack
root=Q+'/core';io.local(root).mkdir(parents=True,exist_ok=False);cases=[]
good=[['Content-Type','application/json']]
for name,status,headers,ready in [('default',200,good,True),('case',200,[['content-TYPE','Application/JSON; Charset=UTF-8']],True),('quoted',200,[['Content-Type','application/json; charset="utf-8"']],True),('missing',200,[],False),('HTML',200,[['Content-Type','text/html']],False),('Latin1',200,[['Content-Type','application/json; charset=iso-8859-1']],False),('status',302,good,False),('boolstatus',True,good,False),('duplicatetype',200,good*2,False),('duplicatecharset',200,[['Content-Type','application/json; charset=utf-8; charset=utf-8']],False),('badcharset',200,[['Content-Type','application/json; charset*=utf-8']],False),('fold',200,[['Content-Type','application/json\r\n']],False),('badname',200,[['Bad Name','x']],False),('gzip',200,good+[['Content-Encoding','gzip']],False),('chunks',200,good+[['Transfer-Encoding','chunked']],True),('bothlengths',200,good+[['Transfer-Encoding','chunked'],['Content-Length','1']],False),('duplength',200,good+[['Content-Length','1'],['Content-Length','1']],False),('negativelength',200,good+[['Content-Length','-1']],False),('floatlength',200,good+[['Content-Length','1.0']],False),('caplength',200,good+[['Content-Length',str(2**20+1)]],False),('maxlength',200,good+[['Content-Length',str(2**20)]],True),('too_many_headers',200,[['X','x']]*513,False)]:
 a=HA(status,headers);b=HB(status,headers);assert a==b and(a['status']=='HEADER_READY')is ready,name;cases.append('header_'+name)
def metadata(name,v,want=None,bad=False,encoded=False):
 raw=v if encoded else json.dumps(v,ensure_ascii=False).encode('utf8');outputs=[]
 for fn in [A,B]:
  try:outputs.append(fn(raw))
  except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError):outputs.append(None)
 assert outputs[0]==outputs[1],name
 if bad:assert outputs[0]is None,name
 else:assert outputs[0]is not None and outputs[0]['prediction_pass']is want,name
 cases.append('metadata_'+name);return outputs[0]
metadata('positive',catalogue(),True);metadata('negative',catalogue(True),False)
for name,title,want in [('lower',catalogue()['message']['items'][0]['title'][0].lower(),True),('ASCIIspaces','  Cipher\tKey\nInstructions in Early Modern Europe: Analysis and Text Edition\r ',True),('punctuation','Cipher Key Instructions in Early Modern Europe Analysis and Text Edition',False),('NBSP','Cipher\u00a0Key Instructions in Early Modern Europe: Analysis and Text Edition',False),('prefix','x'+catalogue()['message']['items'][0]['title'][0],False)]:
 v=catalogue();v['message']['items'][0]['title']=[title];metadata(name,v,want)
v=catalogue();v['message']['items']*=3;v['message']['total-results']=3;p=metadata('three duplicates retained',v,True);assert p['returned_records']==3 and p['selected_record_index']==0
v=catalogue();v['message']['items'].insert(0,copy.deepcopy(catalogue(True)['message']['items'][0]));v['message']['total-results']=2;assert metadata('source order',v,True)['selected_record_index']==1
v=catalogue();v['message']['items']=[];v['message']['total-results']=0;metadata('zero records',v,False)
for field in ['DOI','title','URL','link','type','issued']:
 v=catalogue();v['message']['items'][0].pop(field);p=metadata('missing '+field,v,field not in ['DOI','title']);assert field not in p['records'][0]['field_presence']
for name,doi,want in [('empty','',False),('short registrant','10.123/x',False),('long registrant','10.1234567890/x',False),('empty suffix','10.1234/',False),('punctuation allowed','10.1234/a._;()/:+-Z',True),('too long suffix','10.1234/'+'a'*161,False),('percent','10.1234/a%20b',False)]:
 v=catalogue();v['message']['items'][0]['DOI']=doi;metadata('DOI '+name,v,want)
for name,edit in [('booltotal',lambda v:v['message'].update({'total-results':True})),('badstatus',lambda v:v.update(status='error')),('badtype',lambda v:v.update({'message-type':'work'})),('four records',lambda v:v['message'].update(items=v['message']['items']*4,**{'total-results':4})),('extra abstract',lambda v:v['message']['items'][0].update(abstract='Owned unrequested text')),('DOI bool',lambda v:v['message']['items'][0].update(DOI=True)),('DOI Unicode',lambda v:v['message']['items'][0].update(DOI='10.1234/é')),('title bool',lambda v:v['message']['items'][0].update(title=False)),('title overcap',lambda v:v['message']['items'][0].update(title=['x'*513])),('URL overcap',lambda v:v['message']['items'][0].update(URL='x'*1025)),('bad date',lambda v:v['message']['items'][0].update(issued={'date-parts':[[True]]})),('link overflow',lambda v:v['message']['items'][0].update(link=[{}]*9)),('link extra',lambda v:v['message']['items'][0].update(link=[{'unexpected':'x'}])),('surrogate',lambda v:v['message']['items'][0].update(title=['\ud800']))]:
 v=catalogue();edit(v)
 if name=='surrogate':metadata(name,json.dumps(v,ensure_ascii=True).encode(),bad=True,encoded=True)
 else:metadata(name,v,bad=True)
for name,raw in [('duplicate',b'{"status":"ok","status":"error"}'),('NaN',b'{"x":NaN}'),('badUTF8',b'\xff'),('BOM',b'\xef\xbb\xbf{}'),('deep',b'['*2000+b']'*2000),('bytecap',b'x'*(2**20+1))]:metadata(name,raw,bad=True,encoded=True)
sources={}
for name,c,state,want in [('positive',{},'COMPLETE_ENTITY',True),('empty200',dict(negative=True),'COMPLETE_ENTITY',False),('transport',dict(transport=True),'TRANSPORT_ERROR',None),('http_error',dict(http_error=True,status=500),'NOT_READY_STATUS',None),('HTML',dict(headers=[['Content-Type','text/html']]),'NOT_READY_MIME',None),('URLmismatch',dict(url=URL+'/wrong'),'REPORTED_URL_MISMATCH',None),('overcap',dict(oversize=True,headers=good),'PARTIAL_ENTITY_OVER_CAP',None),('incomplete',dict(incomplete=True),'READ_ERROR',None),('read_error',dict(read_error=True),'READ_ERROR',None),('length_mismatch',dict(headers=good+[['Content-Length','999']]),'PARTIAL_ENTITY_LENGTH_MISMATCH',None),('close_error',dict(close_error=True),'COMPLETE_ENTITY',True),('refusal',dict(body_hex='7b'),'COMPLETE_ENTITY','REFUSED')]:
 source,p=packet(root+'/'+name,c);assert p['source_status']==state,(name,p['source_status']);outputs=[]
 for fn in [PA,PB]:
  try:outputs.append(fn(source))
  except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError):outputs.append(None)
 assert outputs[0]==outputs[1],name
 if want=='REFUSED':assert outputs[0]is None
 else:assert outputs[0]is not None and outputs[0]['prediction_pass']is want,name
 sources[name]=source;cases.append('source_'+name)
bad=[];base=io.read(sources['positive'])
for i,(key,value)in enumerate([('method','HEAD'),('logical_open_calls',True),('creator_pid',0),('complete_entity_SHA256','0'*64),('complete_entity_bytes',True),('finished_utc','1900-01-01T00:00:00Z'),('no_redirect_or_link_follow',False),('source_status','UNKNOWN'),('url',URL+'/wrong')]):
 folder=root+'/bad_'+str(i);io.local(folder).mkdir();raw=io.local(sources['positive']).parent
 for f in raw.iterdir():
  if f.name!='packet.json':io.local(folder+'/'+f.name).open('xb').write(f.read_bytes())
 p=copy.deepcopy(base);p[key]=value;path=folder+'/packet.json';io.write(path,p)
 for fn in [PA,PB]:
  try:fn(path)
  except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError):pass
  else:raise AssertionError('malformed packet accepted')
 bad.append(key)
full=[]
for name,source,want in [('positive',sources['positive'],True),('negative',sources['empty200'],False),('nonpass',sources['transport'],None),('refusal',sources['refusal'],None)]:
 a=run(source,root+'/flow_'+name+'_run',root+'/flow_'+name+'_final.json',True);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is want and a['all_owned_children_ended'];full.append(name)
partials=[]
for role in ['producer','reference']:
 for name,code,limit in [('failure','raise SystemExit(7)',20),('missing','pass',20),('deadline','import time;time.sleep(10)',.1)]:
  def owner(cmd,stem,timeout):return io.owned([io.WORKER,'-I','-S','-B','-c',code],stem,limit)if cmd[7]==role else io.owned(cmd,stem,timeout)
  label=role+'_'+name;a=run(sources['positive'],root+'/partial_'+label+'_run',root+'/partial_'+label+'_final.json',True,owner);assert a['P0']=='PARTIAL_REQUIRED_METADATA_ACTOR'and a['prediction_pass']is None and a['all_owned_children_ended'];partials.append(label)
strict=[]
for b in [b'{"x":1,"x":2}',b'{"x":NaN}',b'{"x":"\\ud800"}',b'\xff']:
 try:io.decode(b)
 except(ValueError,UnicodeError):strict.append(True)
 else:raise AssertionError('strict JSON')
try:pack([('x',1),('x',2)])
except ValueError:duplicate=True
else:raise AssertionError('duplicate final')
t=io.owned([io.WORKER,'-I','-S','-B','-X','utf8','tools/E973_worker.py','producer',sources['positive'],root+'/standalone.json'],root+'/standalone',20);io.write(root+'/standalone_terminal.json',t);assert t['returncode']==0 and t['child_ended']and io.read(root+'/standalone.json')['status']=='COMPLETE';io.write(io.BASE+'/qualification.json',dict(status='PASS',cases=cases,malformed_packet_cases=bad,full_fresh_flows=full,both_position_real_partial_controls=partials,strict_JSON_refusals=strict,duplicate_final_refused=duplicate,standalone_success=True,owned_GET_source_contract_qualified=True,all_owned_children_ended=True,real_transport_unqualified_by_stubs=True,no_actual_request=True));print('E973 independent JSON/header/GET/metadata/fullfinal/process qualification PASS, owned fixtures only.')
