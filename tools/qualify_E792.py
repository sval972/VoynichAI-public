from pathlib import Path
import sys,json,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E792_contract import selection,request_url,metadata,analyze,http_gate
from tools.E792_reference import select,url,describe,inspect,accepted_http
from tools.run_E789 import write,read,now
(R/'results/E792/v1').mkdir(parents=True,exist_ok=False)
c=[dict(name='Other',secondary_alias='x')]*9+[dict(name='Plutei',secondary_alias='plutei')]
base=dict(pager=dict(start=1,maxrecs=20,total=1),records=[dict(title='Other work and other contents',subjec='Plut.30.29',collection='/plutei',pointer=607275,find='607276.cpd')])
sources=[(base,c),({},c),(base,[]),({**base,'records':[]},c)]
for patch in [dict(pointer=True),dict(pointer='/607275'),dict(pointer='６０７２７５'),dict(pointer=-1),dict(pointer='000607275'),dict(subjec='Other'),dict(collection='/other')]:sources.append((dict(pager=base['pager'],records=[{**base['records'][0],**patch}]),c))
no_pointer=copy.deepcopy(base);del no_pointer['records'][0]['pointer'];sources.append((no_pointer,c))
sc=[]
for a,b in sources:
    x=selection(a,b);assert x==select(a,b);sc.append(dict(query=a,collections=b,expected=x))
assert sc[0]['expected']['pointer']==607275 and sc[8]['expected']['pointer']=='000607275' and not sc[-1]['expected']['ready']
URI=[]
for t,p,expected in [('plutei',607275,True),('plutei','000607275',True),('plutei',0,True),('/plutei',607275,False),('plutei',True,False),('plutei',-1,False),('plutei','1/2',False),('plutei','1'*11,False),('plutei','１２',False),('plutei',None,False)]:
    actual=[]
    for fn in [request_url,url]:
        try:actual.append(fn(t,p))
        except ValueError:actual.append(None)
    assert actual[0]==actual[1] and (actual[0] is not None)==expected;URI.append(dict(token=t,pointer=p,expected=actual[0]))
m=dict(title='Hugonis geomantia',subjec='Plut.30.29',descri='Ars notaria; ARS NOTORIA; ars notaria',dmrecord='607275',source=[],rights={},find='607276.cpd')
values=[m,[],{},dict(error='-2'),{**m,'title':[]},{**m,'subjec':''},{**m,'subjec':'Plut. 030.29'},{**m,'dmrecord':True},{**m,'dmrecord':'000607275'},{**m,'dmrecord':607276},{**m,'dmrecord':[]},{**m,'descri':'ars  notaria; ars-notoria; '+chr(0xD800)},{**m,'descri':'ßARS NOTARIA'},dict(title='Other',subjec='PLUT. 30.29')]
mc=[]
for v in values:
    x=metadata(v,607275);assert x==describe(v,607275);mc.append(dict(value=v,expected=x))
assert mc[0]['expected']['scalar_field_index'][2]['literal_casefold_phrase_counts']=={'ars notaria':2,'ars notoria':1}
assert not mc[7]['expected']['dmrecord_relation']['valid_decimal'] and mc[8]['expected']['dmrecord_relation']['equals_requested_pointer'] and not mc[9]['expected']['dmrecord_relation']['equals_requested_pointer']
assert mc[11]['expected']['scalar_field_index'][2]['UTF8_bytes'] is None
u=url('plutei',607275)
ok=dict(status=200,url=u,resolved_url=u,content_type='application/json',content_encoding='identity',error=None,stream=dict(complete=True,eof_seen=True,termination='eof',exception=None,declared_length_matches=True))
hc=[]
for f in read('results/E790/v1/qualification.json')['http_cases']:
    r=copy.deepcopy(f['receipt']);old=f['expected_url']
    for k in ['url','resolved_url']:
        if r.get(k)==old:r[k]=u
    assert http_gate(r,u)==accepted_http(r,u)==f['expected'];hc.append(dict(receipt=r,expected=f['expected']))
bc=[]
payload=[json.dumps(v).encode() for v in values]+[b'{bad',b'NaN',b'1e999',b'\xff',b'\xef\xbb\xbf{}',b'{"title":"x","title":"y"}',b'['*5000+b']'*5000,b' '*2097153]
for b in payload:
    x=analyze(ok,b,u,607275);assert x==inspect(ok,b,u,607275)
    bc.append(dict(body_hex=b.hex() if len(b)<30000 else None,oversize_spaces=len(b)>2097152,expected=x))
import tools.run_E792 as runner
saved=(runner.OUT,runner.RAW,runner.verify,runner.supervise,runner.parent_source)
drivers=[]
for name,calls_expected,stop_expected in [('complete',1,'ONE_METADATA_REQUEST_COMPLETED_NO_FOLLOWUP'),('bad_JSON',1,'ONE_METADATA_REQUEST_COMPLETED_NO_FOLLOWUP'),('HTML',1,'ACCESS_OR_HTML_STOP'),('transfer',1,'TRANSFER_NOT_READY_STOP'),('timeout',1,'CHILD_FAILED_OR_TIMEOUT'),('source_gate',0,'SOURCE_GATE_NOT_READY')]:
    prefix=f'results/E792/v1/synthetic_driver_{name}';(R/prefix).mkdir(exist_ok=False)
    runner.OUT=prefix+'/run';runner.RAW=prefix+'/raw';runner.verify=lambda:None;runner.parent_source=(lambda:({},c)) if name=='source_gate' else (lambda:(base,c));calls=[]
    def fake(command,launch,timeout):
        assert command[-1]=='--request' and 0<timeout<=120;calls.append(0);write(launch,dict(utc=now(),synthetic=True))
        if name=='timeout':return dict(utc=now(),returncode=-1,timeout=True,child_ended=True)
        b=json.dumps(m).encode();r=copy.deepcopy(ok)
        if name=='bad_JSON':b=b'{bad'
        if name=='HTML':b=b'<html>stop</html>'
        if name=='transfer':r['stream']['complete']=False
        p=runner.RAW+'/00_entity.bin';(R/p).write_bytes(b);r['body_path']=p;write(runner.OUT+'/00_receipt.json',r)
        return dict(utc=now(),returncode=0,timeout=False,child_ended=True)
    runner.supervise=fake
    try:runner.main()
    finally:runner.OUT,runner.RAW,runner.verify,runner.supervise,runner.parent_source=saved
    assert len(calls)==calls_expected and read(prefix+'/run/summary.json')['stop_reason']==stop_expected
    drivers.append(dict(name=name,expected_calls=calls_expected,actual_calls=len(calls),expected_stop=stop_expected,summary_path=prefix+'/run/summary.json',network=False))
write('results/E792/v1/path_fixture.json',{})
for p,e in [('results/E792/v1/path_fixture.json',FileExistsError),('../outside_E792.json',ValueError)]:
    try:write(p,{})
    except e:pass
    else:raise AssertionError('path')
write('results/E792/v1/qualification.json',dict(utc=now(),status='PASS',no_network=True,source_free=True,source_cases=sc,URI_cases=URI,metadata_cases=mc,HTTP_fixture=ok,HTTP_cases=hc,body_cases=bc,driver_cases=drivers,path_controls=2,old_retention_and_actual_owned_process_controls_reused_by_hash=True))
print(json.dumps(dict(status='PASS',source_cases=len(sc),URI_cases=len(URI),metadata_cases=len(mc),HTTP_cases=len(hc),body_cases=len(bc),driver_cases=len(drivers))))
