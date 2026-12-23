from pathlib import Path
import sys,json,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E791_contract import selection,request_url,shelfmark_query,analyze,stop_gate
from tools.E791_reference import select,url,records,inspect,reference_stop
from tools.run_E789 import write,read,now
(R/'results/E791/v1').mkdir(parents=True,exist_ok=False)
c=[dict(name='Other',secondary_alias='x')]*9+[dict(name='Plutei',secondary_alias='plutei')]
f=[dict(name='Other',nick='x')]*10+[dict(name='Scheda di catalogo',nick='relati'),dict(name='Titolo',nick='title'),dict(name='Segnatura',nick='subjec')]
sc=[]
sources=[(c,f),([],f),(c,{}),(c,[]),(c,f[:-1]),(c,f+[f[-1]]),(c,f+[f[-2]]),(c,f+[f[-3]]),(c,f[:-1]+[dict(name='segnatura',nick='subjec')]),(c,f[:-1]+[dict(name='Segnatura',nick='SUBJEC')]),(c,[dict(name='X',nick='subjec')]),([dict(name='Plutei',secondary_alias='/plutei')],f)]
for a,b in sources:
    x=selection(a,b);y=select(a,b);assert x==y;sc.append(dict(collections=a,fields=b,expected=x))
assert sc[0]['expected']['ready'] and all(not x['expected']['ready'] for x in sc[1:])
urls=[request_url(i,'plutei') for i in (0,1)];assert urls==[url(i,'plutei') for i in (0,1)]
bad_uri=[(True,'plutei'),(-1,'plutei'),(2,'plutei'),('0','plutei'),(0,'/plutei'),(0,'x%2Fy'),(0,''),(0,None)]
for i,t in bad_uri:
    for fn in [request_url,url]:
        try:fn(i,t)
        except ValueError:pass
        else:raise AssertionError('URI')
base=dict(pager=dict(start=1,maxrecs=20,total=1),records=[dict(collection='plutei',pointer='0012',title='Anonymous ars notaria',subjec='Plut.30.29',relati={'unknown':['raw']})])
qc=[];values=[base,dict(pager=dict(start='01',maxrecs='020',total=0),records=[]),{},dict(error='server')]
for patch in [dict(subjec='PLUT. 30.29'),dict(subjec='Plut. 030.29'),dict(subjec='Plut.30.29 '),dict(subjec=''),dict(subjec=None),dict(subjec=[]),dict(subjec=12),dict(title='Plut.30.29',subjec='other'),dict(collection='other'),dict(pointer=True),dict(pointer='１２')]:
    values.append(dict(pager=base['pager'],records=[{**base['records'][0],**patch}]))
missing=copy.deepcopy(base);del missing['records'][0]['subjec'];values.append(missing)
for v in values:
    x=shelfmark_query(v);y=records(v);assert x==y;qc.append(dict(value=v,expected=x))
assert qc[0]['expected']['records'][0]['locator_lead'] and qc[4]['expected']['records'][0]['locator_lead']
assert not qc[11]['expected']['records'][0]['locator_lead'] # title match alone insufficient
bc=[]
ok=dict(status=200,url=urls[0],resolved_url=urls[0],content_type='application/json',content_encoding='identity',error=None,stream=dict(complete=True,eof_seen=True,termination='eof',exception=None,declared_length_matches=True))
for b in [json.dumps(base).encode(),b'{}',b'{bad',b'NaN',b'1e999',b'\xff',b'\xef\xbb\xbf{}',b'{"pager":{},"pager":{}}',b'['*5000+b']'*5000,b' '*2097153]:
    x=analyze(ok,b,urls[0]);y=inspect(ok,b,urls[0]);assert x==y
    bc.append(dict(body_hex=b.hex() if len(b)<30000 else None,oversize_spaces=len(b)>2097152,expected=x))
import tools.run_E791 as runner
saved=(runner.OUT,runner.RAW,runner.verify,runner.supervise,runner.parent_source)
drivers=[]
for name,calls_expected,stop_expected in [('complete',[0,1],None),('empty',[0,1],None),('bad_JSON',[0,1],None),('HTML',[0],'ACCESS_OR_HTML_STOP'),('transfer',[0],'TRANSFER_NOT_READY_STOP'),('timeout',[0],'CHILD_FAILED_OR_TIMEOUT'),('source_gate',[],'SOURCE_TOKEN_NOT_READY')]:
    prefix=f'results/E791/v1/synthetic_driver_{name}';(R/prefix).mkdir(exist_ok=False)
    runner.OUT=prefix+'/run';runner.RAW=prefix+'/raw';runner.verify=lambda:None
    runner.parent_source=(lambda:([],f)) if name=='source_gate' else (lambda:(c,f))
    calls=[]
    def fake(command,launch,timeout):
        i=int(command[-1]);assert i==len(calls) and 0<timeout<=120;calls.append(i)
        write(launch,dict(utc=now(),synthetic=True))
        if name=='timeout':return dict(utc=now(),returncode=-1,timeout=True,child_ended=True)
        plan=read(f'{runner.OUT}/{i:02d}_plan.json');r=copy.deepcopy(ok);r.update(url=plan['url'],resolved_url=plan['url'])
        b=json.dumps(base).encode()
        if name=='empty':b=b'{"pager":{"start":1,"maxrecs":20,"total":0},"records":[]}'
        if name=='bad_JSON' and i==0:b=b'{bad'
        if name=='HTML' and i==0:b=b'<html>stop</html>'
        if name=='transfer' and i==0:r['stream']['complete']=False
        p=f'{runner.RAW}/{i:02d}_entity.bin';(R/p).write_bytes(b);r['body_path']=p;write(f'{runner.OUT}/{i:02d}_receipt.json',r)
        return dict(utc=now(),returncode=0,timeout=False,child_ended=True)
    runner.supervise=fake
    try:runner.main()
    finally:runner.OUT,runner.RAW,runner.verify,runner.supervise,runner.parent_source=saved
    summary=read(prefix+'/run/summary.json');assert calls==calls_expected and summary['stop_reason']==stop_expected
    drivers.append(dict(name=name,expected_calls=calls_expected,actual_calls=calls,expected_stop=stop_expected,summary_path=prefix+'/run/summary.json',network=False))
write('results/E791/v1/qualification.json',dict(utc=now(),status='PASS',source_free=True,no_network=True,source_cases=sc,URLs=urls,invalid_URI_controls=bad_uri,query_cases=qc,body_cases=bc,HTTP_fixture=ok,driver_cases=drivers,old_HTTP_JSON_pager_process_retention_qualifications_reused_by_hash=True))
print(json.dumps(dict(status='PASS',source_cases=len(sc),URI_controls=len(bad_uri),query_cases=len(qc),body_cases=len(bc),driver_cases=len(drivers))))
