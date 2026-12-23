from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E789_contract import URL,CAP,http_gate,body_gate,label_lead
from tools.E789_reference import EXPECTED,admitted_http,inspect_body,named
from tools.run_E789 import write,supervise,NoRedirect
from urllib.request import ProxyHandler
(R/'results/E789/v1').mkdir(parents=True,exist_ok=False);assert URL==EXPECTED and CAP==2097152
assert ProxyHandler({}).proxies=={} and NoRedirect().redirect_request(None,None,None,None,None,None) is None
bodies=[b'[]',b'{}',b'null',b'"x"',b'true',b'[1]',b'[{"alias":"/a","name":"Plutei"}]',b'[{"alias":"a","name":"Other","unknown":{"x":[1,2]},"ddpublish":"0"},{"alias":"a","name":"Other"}]',b'[{"alias":"a","name":""}]',b'[{"alias":null,"name":"Plutei"}]',b'[{"alias":["a"],"name":"Plutei"}]',b'[{"alias":"a","name":true}]',b'[{"alias":"a"}]',b'[{"name":"Plutei"}]',b'[{"alias":"a","name":"x","name":"Plutei"}]',b'[{"alias":"a","name":"x","n":NaN}]',b'[{"alias":"a","name":"x","n":1e999}]',b'\xff',b'\xef\xbb\xbf[]',b'<html>ClientChallenge</html>',b'['*5000+b']'*5000,b'[{"alias":"\\ud800","name":"Plutei"}]',json.dumps([dict(alias='a',name='Other')]*2000).encode(),json.dumps([dict(alias='a',name='Other')]*2001).encode()]
bs=[]
for body in bodies:
    a=body_gate(body);b=inspect_body(body);assert a==b
    bs.append(dict(source='hex',body_hex=body.hex(),bytes=len(body),body_sha256=hashlib.sha256(body).hexdigest(),producer=a,independent=b))
for kind,body in [('exact_cap_empty_list',b'[]'+b' '*(CAP-2)),('oversize_spaces',b' '*(CAP+1))]:
    a=body_gate(body);b=inspect_body(body);assert a==b;bs.append(dict(source=kind,bytes=len(body),body_sha256=hashlib.sha256(body).hexdigest(),producer=a,independent=b))
ok=dict(status=200,url=URL,resolved_url=URL,content_type='application/json',content_encoding='identity',error=None,stream=dict(complete=True,eof_seen=True,termination='eof',exception=None,declared_length_matches=True))
hs=[]
variants=[({},True)]+[({'status':x},False) for x in [401,403,429,302,500]]+[({'content_type':x},e) for x,e in [('text/plain',True),('text/json',True),('text/html',False),('application/xhtml+xml',False),('application/octet-stream',False),('TEXT/PLAIN',False)]]+[({'content_encoding':x},e) for x,e in [('Identity',True),('',True),('gzip',False),(None,False)]]+[({'url':URL+'x','resolved_url':URL+'x'},False),({'resolved_url':URL+'/'},False),({'error':'timeout'},False),({'stream':None},False)]
for patch,e in variants:
    r={**copy.deepcopy(ok),**patch};assert http_gate(r)==admitted_http(r)==e;hs.append(dict(receipt=r,expected=e))
for key,value in [('complete',False),('complete',1),('eof_seen',False),('termination','byte_cap'),('exception',{}),('declared_length_matches',False),('declared_length_matches',0),('declared_length_matches',1),('declared_length_matches','true')]:
    r=copy.deepcopy(ok);r['stream'][key]=value;assert not http_gate(r) and not admitted_http(r);hs.append(dict(receipt=r,expected=False))
r=copy.deepcopy(ok);r['stream']['declared_length_matches']=None;assert http_gate(r)==admitted_http(r)==True;hs.append(dict(receipt=r,expected=True))
labels=[]
for name,e in [('Plutei',True),('PLUTEI',True),('Fondo Plutei',True),('NonPlutei',False),('_Plutei_',False),('αPlutei',False),('Plutei-1',True),('Ｐｌｕｔｅｉ',False),('Medicea Laurenziana',True),('Antimedicealaurenziana',True),('medicea',False),('Other',False),('plutei\u0301',True)]:
    assert label_lead(name)==bool(named(name))==e;labels.append(dict(name=name,expected=e))
write('results/E789/v1/exclusive_fixture.json',dict(value='\ud800',no_source=True))
assert json.loads((R/'results/E789/v1/exclusive_fixture.json').read_text())['value']=='\ud800'
for p,exc in [('results/E789/v1/exclusive_fixture.json',FileExistsError),('../outside_E789.json',ValueError)]:
    try:write(p,{})
    except exc:pass
    else:raise AssertionError('exclusive/path')
cases=[]
for name,code,timeout,expected_timeout,expected_rc in [('success','print("ok")',5,False,0),('failure','raise SystemExit(7)',5,False,7),('timeout','import time; print("started",flush=True); time.sleep(30)',0.2,True,None)]:
    path=f'results/E789/v1/supervisor_{name}_launch.json';s=supervise([sys.executable,'-X','utf8','-c',code],path,timeout)
    assert s['child_ended'] and s['timeout']==expected_timeout
    if not expected_timeout:assert s['returncode']==expected_rc
    cases.append(dict(name=name,result=s,launch_path=path,expected_timeout=expected_timeout,expected_returncode=expected_rc,no_network=True))
write('results/E789/v1/qualification.json',dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',no_network=True,source_free=True,body_fixtures=bs,http_fixtures=hs,label_fixtures=labels,supervisor_cases=cases,path_controls=2,exclusive_JSON_surrogate_roundtrip=True,no_redirect_and_direct_no_proxy_handlers=True,retention_qualification_reused_by_hash='results/OP005/v1/independent_audit_v2.json',old_JSON_qualification_replayed_by_final_audit=True,limits='Finite HTTP/schema/Unicode/label/size and owned-process controls; not actual tenant access, historical identity or universal wire framing'))
print(json.dumps(dict(status='PASS',body_cases=len(bs),HTTP_cases=len(hs),label_cases=len(labels),owned_process_cases=len(cases),source_or_network=False)))
