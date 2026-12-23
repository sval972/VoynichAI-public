from pathlib import Path
import sys,json,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E794_contract import selection,request_url,tree,analyze,http_gate
from tools.E794_reference import select,url,structure,inspect,accepted_http
from tools.E794_fixture_data import tree_cases,page
from tools.run_E789 import write,read,now
(R/'results/E794/v1').mkdir(parents=True,exist_ok=False)
c=[dict(name='Other',secondary_alias='x')]*9+[dict(name='Plutei',secondary_alias='plutei')]
q=dict(pager=dict(start=1,maxrecs=20,total=1),records=[dict(title='Parent',subjec='Plut.30.29',collection='/plutei',pointer=607275)])
m=dict(title='Parent',subjec='Plut.30.29',dmrecord='607275',find='607276.cpd')
sources=[(q,c,m),({},c,m),(q,[],m)]
for patch in [dict(dmrecord=True),dict(dmrecord='607276'),dict(find=[]),dict(find='607276.CPD'),dict(subjec='other'),dict(find='different.cpd')]:sources.append((q,c,{**m,**patch}))
sc=[]
for a,b,d in sources:
    x=selection(a,b,d);assert x==select(a,b,d);sc.append(dict(query=a,collections=b,metadata=d,expected=x))
assert sc[0]['expected']['parent_find']=='607276.cpd' and sc[-1]['expected']['ready'] and all(not f['expected']['ready'] for f in sc[1:-1])
uris=[]
for t,p in [('plutei',607275),('plutei','000607275'),('/plutei',607275),('plutei',True),('plutei',-1),('plutei','1/2')]:
    values=[]
    for fn in [request_url,url]:
        try:values.append(fn(t,p))
        except ValueError:values.append(None)
    assert values[0]==values[1];uris.append(dict(token=t,pointer=p,expected=values[0]))
tc=[]
for name,v,ready in tree_cases():
    a=tree(v);b=structure(v);assert a==b,(name,a,b)
    assert (a['P2']=='TREE_PAGE_SCHEMA_ONLY')==ready,name
    tc.append(dict(name=name,expected=a,expected_ready=ready))
assert tc[2]['expected']['exact_typed_duplicate_indices']['pageptr']==[[0,3],[1,4]]
u=url('plutei',607275);ok=dict(status=200,url=u,resolved_url=u,content_type='application/json',content_encoding='identity',error=None,stream=dict(complete=True,eof_seen=True,termination='eof',exception=None,declared_length_matches=True))
hc=[]
for f in read('results/E792/v1/qualification.json')['HTTP_cases']:
    r=copy.deepcopy(f['receipt']);old='https://tecabml.contentdm.oclc.org/digital/bl/dmwebservices/index.php?q=dmGetItemInfo/plutei/607275/json'
    for key in ['url','resolved_url']:
        if r.get(key)==old:r[key]=u
    assert http_gate(r,u)==accepted_http(r,u)==f['expected'];hc.append(dict(receipt=r,expected=f['expected']))
base=dict(type='Document',page=[page()]);bc=[]
for body in [json.dumps(base).encode(),b'{}',b'{bad',b'NaN',b'1e999',b'\xff',b'\xef\xbb\xbf{}',b'{"type":"X","type":"Y"}',b'['*5000+b']'*5000,b' '*4194305]:
    a=analyze(ok,body,u);assert a==inspect(ok,body,u)
    bc.append(dict(body_hex=body.hex() if len(body)<30000 else None,oversize_spaces=len(body)>4194304,expected=a))
import tools.run_E794 as runner
saved=(runner.OUT,runner.RAW,runner.verify,runner.supervise,runner.parent_source)
drivers=[]
for name,calls_expected,stop_expected in [('complete',1,'ONE_STRUCTURE_REQUEST_COMPLETED_NO_FOLLOWUP'),('bad_JSON',1,'ONE_STRUCTURE_REQUEST_COMPLETED_NO_FOLLOWUP'),('HTML',1,'ACCESS_OR_HTML_STOP'),('transfer',1,'TRANSFER_NOT_READY_STOP'),('timeout',1,'CHILD_FAILED_OR_TIMEOUT'),('source_gate',0,'SOURCE_GATE_NOT_READY')]:
    prefix=f'results/E794/v1/synthetic_driver_{name}';(R/prefix).mkdir(exist_ok=False)
    runner.OUT=prefix+'/run';runner.RAW=prefix+'/raw';runner.verify=lambda:None;runner.parent_source=(lambda:({},c,m)) if name=='source_gate' else (lambda:(q,c,m));calls=[]
    def fake(command,launch,timeout):
        assert command[-1]=='--request' and 0<timeout<=120;calls.append(0);write(launch,dict(utc=now(),synthetic=True))
        if name=='timeout':return dict(utc=now(),returncode=-1,timeout=True,child_ended=True)
        body=json.dumps(base).encode();r=copy.deepcopy(ok)
        if name=='bad_JSON':body=b'{bad'
        if name=='HTML':body=b'<html>stop</html>'
        if name=='transfer':r['stream']['complete']=False
        p=runner.RAW+'/00_entity.bin';(R/p).write_bytes(body);r['body_path']=p;write(runner.OUT+'/00_receipt.json',r)
        return dict(utc=now(),returncode=0,timeout=False,child_ended=True)
    runner.supervise=fake
    try:runner.main()
    finally:runner.OUT,runner.RAW,runner.verify,runner.supervise,runner.parent_source=saved
    assert len(calls)==calls_expected and read(prefix+'/run/summary.json')['stop_reason']==stop_expected
    drivers.append(dict(name=name,actual_calls=len(calls),expected_calls=calls_expected,expected_stop=stop_expected,summary_path=prefix+'/run/summary.json',network=False))
write('results/E794/v1/path_fixture.json',{})
for p,e in [('results/E794/v1/path_fixture.json',FileExistsError),('../outside_E794.json',ValueError)]:
    try:write(p,{})
    except e:pass
    else:raise AssertionError('path')
write('results/E794/v1/qualification.json',dict(utc=now(),status='PASS',no_network=True,source_free=True,source_cases=sc,URI_cases=uris,tree_cases=tc,HTTP_fixture=ok,HTTP_cases=hc,body_cases=bc,driver_cases=drivers,path_controls=2,old_actual_owned_process_retention_reused_by_hash=True))
print(json.dumps(dict(status='PASS',sources=len(sc),URIs=len(uris),trees=len(tc),HTTP=len(hc),bodies=len(bc),drivers=len(drivers))))
