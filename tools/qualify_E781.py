from pathlib import Path
from datetime import datetime,timezone
from copy import deepcopy
import json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E781_contract import catalogue,metadata,http_gate,query_url,metadata_url
from tools.E781_reference import inspect_catalogue,inspect_metadata,admitted_http,expected_query
from tools.run_E781 import exclusive_json
OUT=R/'results/E781/v1';OUT.mkdir(parents=True,exist_ok=False)
fixtures=[]
def raw(v):return json.dumps(v,ensure_ascii=False).encode()
def check(kind,name,body,expected,identity='item'):
    p=catalogue(body) if kind=='catalogue' else metadata(body,identity)
    r=inspect_catalogue(body) if kind=='catalogue' else inspect_metadata(body,identity)
    assert p==r,(name,p,r)
    for k,v in expected.items():assert p[k]==v,(name,k,p[k],v)
    fixtures.append(dict(kind=kind,name=name,body_hex=body.hex(),identifier=identity,expected=expected,producer=p,independent=r))
cat={'responseHeader':{'status':0,'params':{'q':'example'}},'response':{'numFound':0,'start':0,'docs':[]}}
check('catalogue','empty',raw(cat),{'admitted':True,'selected':[]})
docs=[{'identifier':'a','title':'Hermes'},{'identifier':'a','title':'Hermes'},{'identifier':'../bad','title':'Hermes'},{'identifier':'b','title':['x','HERMES journal']},{'identifier':'no','title':'Hermesian'},{'identifier':'c','title':'Hermes'},{'identifier':'d','title':'Hermes'},{'identifier':['ambiguous'],'title':'Hermes'},{'identifier':'bad-title','title':['Hermes',3]},{'identifier':'é','title':'Hermes'},None]
c=deepcopy(cat);c['response'].update(numFound=len(docs),docs=docs);check('catalogue','first_three_order_and_unsafe',raw(c),{'admitted':True,'selected':['a','b','c']})
for name,path,val,reason in [('bool_count',['response','numFound'],True,'BOUNDS_NOT_READY'),('offset',['response','start'],1,'BOUNDS_NOT_READY'),('negative',['response','numFound'],-1,'BOUNDS_NOT_READY'),('bool_status',['responseHeader','status'],False,'SCHEMA_NOT_READY'),('float_status',['responseHeader','status'],0.0,'SCHEMA_NOT_READY'),('oversize_docs',['response','docs'],[None]*51,'BOUNDS_NOT_READY'),('not_list',['response','docs'],{},'BOUNDS_NOT_READY')]:
    v=deepcopy(cat);v[path[0]][path[1]]=val;check('catalogue',name,raw(v),{'admitted':False,'reason':reason})
for name,body in [('duplicate',b'{"response":{},"response":{}}'),('NaN',b'{"x":NaN}'),('infinity',b'{"x":1e999}'),('invalid_utf8',b'\xff'),('HTML_challenge',b'<title>Client Challenge</title>'),('JSONP',b'callback({})'),('truncated',b'{"response":')]:check('catalogue',name,body,{'admitted':False,'reason':'JSON_NOT_READY'})
for name,v in [('array',[]),('error',{'error':'missing'}),('errcode',{'errcode':0}),('false_success',{'success':False})]:check('catalogue',name,raw(v),{'admitted':False,'reason':'OBJECT_OR_ERROR_NOT_READY'})
m={'metadata':{'identifier':'item','title':'Hermes: Zeitschrift fuer klassische Philologie','date':'1874-01-01','year':'1874','volume':'VIII'},'files':[{'name':'literal odd name.pdf','format':'Text PDF','private':'true','source':'derivative','size':'123','md5':'x','sha1':'y'},{'name':'raw.jp2','format':'JPEG 2000'}]}
check('metadata','qualified_literal_private_file',raw(m),{'admitted':True,'reason':'CONTAINER_METADATA_ONLY'})
for name,changes,reason in [('wrong_year',{'year':'1875'},'LEAD_OR_UNKNOWN'),('conflicting_years',{'year':['1874','1875']},'LEAD_OR_UNKNOWN'),('ambiguous_year',{'year':'1874?'},'LEAD_OR_UNKNOWN'),('bool_year',{'year':True},'LEAD_OR_UNKNOWN'),('volume_conflict',{'volume':['8','9']},'LEAD_OR_UNKNOWN'),('unknown_volume',{'volume':'v.8?'},'LEAD_OR_UNKNOWN'),('no_journal',{'title':'Hermes'},'LEAD_OR_UNKNOWN'),('mixed_title',{'title':['Hermes',3]},'LEAD_OR_UNKNOWN'),('wrong_identifier',{'identifier':'else'},'METADATA_SCHEMA_OR_ID_NOT_READY')]:
    v=deepcopy(m);v['metadata'].update(changes);check('metadata',name,raw(v),{'reason':reason,'admitted':reason!='METADATA_SCHEMA_OR_ID_NOT_READY'})
for name,v in [('empty_array',[]),('error',{'error':'unavailable'}),('files_wrongtype',{'metadata':m['metadata'],'files':[None]})]:check('metadata',name,raw(v),{'admitted':False})
for key in ['year','date','volume']:
    v=deepcopy(m);v['metadata'].pop(key)
    check('metadata','missing_'+key,raw(v),{'admitted':True,'reason':'LEAD_OR_UNKNOWN' if key=='volume' else 'CONTAINER_METADATA_ONLY'})
base=dict(status=200,url='https://x',resolved_url='https://x',content_type='application/json',content_encoding='identity',error=None,stream=dict(complete=True,eof_seen=True,termination='eof',exception=None,declared_length_matches=True))
http=[]
for key,val in [(None,None),('status',403),('resolved_url','https://other'),('content_type','text/html'),('content_encoding','gzip'),('error','failed'),('stream',{}),('stream',dict(base['stream'],complete=False)),('stream',dict(base['stream'],declared_length_matches=False))]:
    v=deepcopy(base)
    if key:v[key]=val
    assert http_gate(v)==admitted_http(v)==(key is None)
    http.append(dict(receipt=v,expected=key is None))
assert query_url()==expected_query()
for identity in ['../x','a/b','x?y','x#z','é','a'*101,True,['x']]:
    try:metadata_url(identity)
    except ValueError:pass
    else:raise AssertionError(identity)
assert metadata_url('a-b_0.1')=='https://archive.org/metadata/a-b_0.1'
exclusive_json('results/E781/v1/exclusive_fixture.json',{'source_free':True})
for path,exc in [('results/E781/v1/exclusive_fixture.json',FileExistsError),('../outside_E781.json',ValueError)]:
    try:exclusive_json(path,{})
    except exc:pass
    else:raise AssertionError('exclusive path')
out=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',source_free=True,no_network=True,fixtures=fixtures,http_fixtures=http,url_exact=query_url(),unsafe_ID_controls=8,path_controls=2,limits='Mechanical gates and two implementations; not endpoint support or historical identity')
exclusive_json('results/E781/v1/qualification.json',out)
print(json.dumps(dict(status='PASS',json_fixtures=len(fixtures),http_fixtures=len(http),unsafe_ID_controls=8,path_controls=2)))
