from pathlib import Path
from datetime import datetime,timezone
import json,sys,copy,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E790_contract import source_token,request_url,http_gate,stop_gate,fields,query,analyze
from tools.E790_reference import reference_token,expected_url,accepted_http,reference_stop,reference_fields,reference_query,inspect
from tools.run_E789 import write,read,now
(R/'results/E790/v1').mkdir(parents=True,exist_ok=False)
tc=[]
for rows in [[],{},[dict(name='Other',secondary_alias='x')],[dict(name='Plutei',secondary_alias='plutei')],[dict(name='Plutei',alias='/plutei')],[dict(name='Plutei',secondary_alias='/plutei'),dict(name='Plutei',secondary_alias='plutei')],[dict(name='Plutei',secondary_alias='x/y')],[dict(name='Plutei',secondary_alias='..')],[dict(name='Plutei',secondary_alias='a'*101)],[dict(name='Plutei',secondary_alias='Ａ')],[dict(name='Plutei',secondary_alias=True)],[dict(name='Plutei',secondary_alias='x_1-A')]]:
    a=source_token(rows);b=reference_token(rows);assert a==b;tc.append(dict(rows=rows,producer=a,independent=b))
urls=[request_url(i,'plutei') for i in range(3)];assert urls==[expected_url(i,'plutei') for i in range(3)]
for i,t in [(True,'plutei'),(-1,'plutei'),(3,'plutei'),('0','plutei'),(0,'/plutei'),(0,'x%2Fy'),(0,'a.b'),(0,''),(0,None)]:
    for fn in [request_url,expected_url]:
        try:fn(i,t)
        except ValueError:pass
        else:raise AssertionError('URI controls')
fc=[]
for v in [[],{},[dict(name='Title',nick='title')],[dict(name='Title',nick='Title')],[dict(name='Title',nick='title')]*2,[dict(name='Title')],[dict(name='',nick='title')],[dict(name='X',nick=['title'])],[dict(name='X',nick='..')],[dict(name='X',nick='x',hide='1',search='0'),dict(name='Title',nick='title')],[dict(name='X',nick='x')]*499+[dict(name='Title',nick='title')],[dict(name='Title',nick='title')]*501]:
    a=fields(v);b=reference_fields(v);assert a==b;fc.append(dict(value=v,producer=a,independent=b))
base=dict(pager=dict(start=1,maxrecs=20,total=1),records=[dict(collection='plutei',pointer=12,title='Plut.30.29')])
queries=[base,dict(pager=dict(start='01',maxrecs='020',total='1'),records=[dict(collection='/plutei',pointer='00012',title='PLUT. 30.29')]),dict(pager=dict(start=1,maxrecs=20,total=0),records=[]),dict(error='blocked'),{},[],dict(pager={},records=[]),dict(pager=dict(start=1,maxrecs=0,total=0),records=[]),dict(pager=dict(start=1,maxrecs=21,total=0),records=[]),dict(pager=dict(start=True,maxrecs=20,total=1),records=base['records']),dict(pager=dict(start=1,maxrecs=20.0,total=1),records=base['records']),dict(pager=dict(start=1,maxrecs='２０',total=1),records=base['records']),dict(pager=dict(start=1,maxrecs=20,total='9'*5000),records=base['records']),dict(pager=dict(start=1,maxrecs=20,total=0),records=base['records']),dict(pager=dict(start=1,maxrecs=20,total=21),records=base['records']*21)]
for patch in [dict(pointer=True),dict(pointer=-1),dict(pointer='1'*11),dict(pointer=1.5),dict(pointer='１２'),dict(title='Plut.30.29.'),dict(title=' Plut.30.29'),dict(collection='other'),dict(collection='/plutei',pointer=0),dict(title='Plut. 30.29')]:queries.append(dict(pager=base['pager'],records=[{**base['records'][0],**patch}]))
qc=[]
for v in queries:
    a=query(v);b=reference_query(v);assert a==b,(v,a,b);qc.append(dict(value=v,producer=a,independent=b))
ok=dict(status=200,url=urls[0],resolved_url=urls[0],content_type='application/json',content_encoding='identity',error=None,stream=dict(complete=True,eof_seen=True,termination='eof',exception=None,declared_length_matches=True))
hc=[]
old=read('results/E789/v1/qualification.json')
oldURL='https://tecabml.contentdm.oclc.org/digital/bl/dmwebservices/index.php?q=dmGetCollectionList/json'
for f in old['http_fixtures']:
    r=copy.deepcopy(f['receipt'])
    for key in ['url','resolved_url']:
        if r.get(key)==oldURL:r[key]=urls[0]
    a=http_gate(r,urls[0]);b=accepted_http(r,urls[0]);assert a==b==f['expected'];hc.append(dict(receipt=r,expected_url=urls[0],expected=a))
sc=[]
for patch,body,expected in [({},b'{}',None),({'status':403},b'{}','ACCESS_OR_HTML_STOP'),({'content_type':'text/html'},b'[]','ACCESS_OR_HTML_STOP'),({},b' \n<!DOCTYPE html>','ACCESS_OR_HTML_STOP'),({'error':'socket'},b'', 'TRANSFER_NOT_READY_STOP'),({'stream':None},b'', 'TRANSFER_NOT_READY_STOP')]:
    r={**copy.deepcopy(ok),**patch};assert stop_gate(r,body)==reference_stop(r,body)==expected;sc.append(dict(receipt=r,body_hex=body.hex(),expected=expected))
bc=[]
payloads=[b'[]',b'{}',b'[{"name":"Title","nick":"title"}]',b'[{"name":"X","nick":"x","nick":"title"}]',b'NaN',b'1e999',b'\xff',b'\xef\xbb\xbf[]',b'['*5000+b']'*5000,json.dumps(base).encode()]
for index in [0,1]:
    r={**copy.deepcopy(ok), 'url':urls[index], 'resolved_url':urls[index]}
    for body in payloads:
        a=analyze(index,r,body,urls[index]);b=inspect(index,r,body,urls[index]);assert a==b;bc.append(dict(index=index,receipt=r,body_hex=body.hex(),expected_url=urls[index],producer=a,independent=b))
    for source,body in [('oversize_spaces',b' '*2097153),('exact_cap_empty_list',b'[]'+b' '*(2097152-2))]:
        a=analyze(index,r,body,urls[index]);b=inspect(index,r,body,urls[index]);assert a==b;bc.append(dict(source=source,index=index,receipt=r,expected_url=urls[index],producer=a,independent=b))
import tools.run_E790 as runner
saved=(runner.OUT,runner.RAW,runner.verify,runner.supervise,runner.parent_source)
drivers=[]
scenarios=[('complete',[0,1,2],None),('no_title',[0],'FIELD_GATE_NOT_READY'),('field403',[0],'ACCESS_OR_HTML_STOP'),('query_HTML',[0,1],'ACCESS_OR_HTML_STOP'),('query_bad_JSON',[0,1,2],None),('query_transfer',[0,1],'TRANSFER_NOT_READY_STOP'),('timeout',[0],'CHILD_FAILED_OR_TIMEOUT')]
for name,expected_calls,expected_stop in scenarios:
    prefix=f'results/E790/v1/synthetic_driver_{name}';(R/prefix).mkdir(exist_ok=False)
    runner.OUT=prefix+'/run';runner.RAW=prefix+'/raw';runner.verify=lambda:None
    runner.parent_source=lambda:[dict(name='Other',secondary_alias='x')]*9+[dict(name='Plutei',alias='/plutei',secondary_alias='plutei')]
    calls=[]
    def fake(command,launch,timeout):
        i=int(command[-1]);assert command[-2]=='--request' and 0<timeout<=120 and i==len(calls);calls.append(i)
        write(launch,dict(utc=now(),synthetic=True,child_pid=0,parent_pid=0))
        if name=='timeout':return dict(utc=now(),returncode=-1,timeout=True,child_ended=True,child_pid=0,parent_pid=0)
        p=read(f'{runner.OUT}/{i:02d}_plan.json');body=json.dumps([dict(name='Title',nick='title')] if i==0 else base).encode()
        if name=='no_title' and i==0:body=b'[]'
        if name=='query_bad_JSON' and i==1:body=b'{bad'
        if name=='query_HTML' and i==1:body=b'<html>unidentified</html>'
        path=f'{runner.RAW}/{i:02d}_entity.bin';(R/path).write_bytes(body)
        r=copy.deepcopy(ok);r.update(url=p['url'],resolved_url=p['url'],body_path=path)
        if name=='field403' and i==0:r['status']=403
        if name=='query_transfer' and i==1:r['stream']['complete']=False
        write(f'{runner.OUT}/{i:02d}_receipt.json',r)
        return dict(utc=now(),returncode=0,timeout=False,child_ended=True,child_pid=0,parent_pid=0)
    runner.supervise=fake
    try:runner.main()
    finally:runner.OUT,runner.RAW,runner.verify,runner.supervise,runner.parent_source=saved
    summary_path=prefix+'/run/summary.json';assert calls==expected_calls and read(summary_path)['stop_reason']==expected_stop
    log=prefix+'/actual_call_indices.json';write(log,calls)
    drivers.append(dict(name=name,synthetic_child_completions=True,actual_network=False,call_indices=calls,expected_calls=expected_calls,expected_stop=expected_stop,summary_path=summary_path,call_log=log))
write('results/E790/v1/exclusive_fixture.json',dict(no_network=True))
for p,e in [('results/E790/v1/exclusive_fixture.json',FileExistsError),('../outside_E790.json',ValueError)]:
    try:write(p,{})
    except e:pass
    else:raise AssertionError('path')
write('results/E790/v1/qualification.json',dict(utc=now(),status='PASS',no_network=True,source_free=True,token_cases=tc,URLs=urls,field_cases=fc,query_cases=qc,http_cases=hc,stop_cases=sc,body_cases=bc,driver_cases=drivers,invalid_URI_controls=9,path_controls=2,old_owned_process_qualification_reused_by_hash=True,limits='Finite synthetic mechanics/scheduling controls only, not actual metadata, endpoint semantics or witness identity'))
print(json.dumps(dict(status='PASS',tokens=len(tc),field_cases=len(fc),query_cases=len(qc),HTTP_cases=len(hc),stop_cases=len(sc),body_cases=len(bc),synthetic_driver_cases=len(drivers),network=False)))
