from pathlib import Path
import sys,json,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E793_contract import selection,request_url,component_query,metadata,analyze
from tools.E793_reference import select,url,query,metadata as describe,inspect
from tools.run_E789 import write,read,now
(R/'results/E793/v1').mkdir(parents=True,exist_ok=False)
ident='IT:FI0100_Plutei_30.29_0016';title='Aristotelis Ars Notaria';entry='XVII. '+title+'; Aristoteles; {'+ident+'}'
c=[dict(name='Other',secondary_alias='x')]*9+[dict(name='Plutei',secondary_alias='plutei')]
fs=[dict(name='X',nick=k) for k in ['title','subjec','conten','relati']]+[dict(name='Identificativo',nick='identi')]
volume=dict(source='Other|'+entry+'|'+entry)
sources=[(c,fs,volume),([],fs,volume),(c,{},volume),(c,fs[:-1],volume),(c,fs+[fs[-1]],volume),(c,fs,{}),(c,fs,dict(source=[]))]
for e in [entry.replace('XVII. ','XVII.'),entry.replace('XVII. ','ABC. '),entry.replace(title,title.lower()),entry.replace('Aristoteles;','Anonymous;'),entry.replace('{','').replace('}',''),entry.replace('_0016','_001６'),entry.replace('_0016','_00016'),'IIII. '+title+'; Aristoteles; {'+ident+'}']:
    sources.append((c,fs,dict(source=e)))
sc=[]
for c0,f0,v0 in sources:
    a=selection(c0,f0,v0);assert a==select(c0,f0,v0);sc.append(dict(collections=c0,fields=f0,volume=v0,expected=a))
assert sc[0]['expected']['entry_index']==1 and sc[-1]['expected']['ready'] and all(not d['expected']['ready'] for d in sc[1:-1])
uris=[]
for i,t,v in [(0,'plutei',ident),(1,'plutei',123),(1,'plutei','00123'),(1,'plutei',0),(True,'plutei',ident),(2,'plutei',ident),(0,'/plutei',ident),(0,'plutei','{'+ident+'}'),(0,'plutei',ident+'/x'),(1,'plutei',True),(1,'plutei',-1),(1,'plutei','1'*11)]:
    values=[]
    for fn in [request_url,url]:
        try:values.append(fn(i,t,v))
        except ValueError:values.append(None)
    assert values[0]==values[1];uris.append(dict(index=i,token=t,value=v,expected=values[0]))
base=dict(pager=dict(start=1,maxrecs=20,total=1),records=[dict(title=title,identi=ident,collection='/plutei',pointer='00123',conten='Plut.30.29',subjec={})])
queries=[base,dict(pager=dict(start=1,maxrecs=20,total=0),records=[]),{},dict(error='server')]
for patch in [dict(identi='Other'),dict(title='Different title'),dict(collection='other'),dict(identi=[]),dict(pointer=True)]:queries.append(dict(pager=base['pager'],records=[{**base['records'][0],**patch}]))
queries.append(dict(pager=dict(start=1,maxrecs=20,total=2),records=[{**base['records'][0],'pointer':8},{**base['records'][0],'pointer':9}]))
qc=[]
for v in queries:
    a=component_query(v,ident,title);assert a==query(v,ident,title);qc.append(dict(value=v,expected=a))
assert qc[4]['expected']['selected_record_index'] is None and qc[5]['expected']['selected_pointer']=='00123' and qc[-1]['expected']['selected_pointer']==8
m=dict(title=title,identi=ident,conten='Plut.30.29',subjec={},descri='Ars notaria; ARS NOTORIA',dmrecord='00123')
values=[m,{},[],dict(error='x'),{**m,'identi':None},{**m,'identi':ident+'x'},{**m,'title':[]},{**m,'dmrecord':True},{**m,'dmrecord':123},{**m,'dmrecord':124},{**m,'descri':chr(0xD800)}]
mc=[]
for v in values:
    a=metadata(v,ident,'00123');assert a==describe(v,ident,'00123');mc.append(dict(value=v,expected=a))
ok=dict(status=200,url=url(0,'plutei',ident),resolved_url=url(0,'plutei',ident),content_type='application/json',content_encoding='identity',error=None,stream=dict(complete=True,eof_seen=True,termination='eof',exception=None,declared_length_matches=True))
bc=[]
for i in (0,1):
    u=url(i,'plutei',ident if i==0 else '00123');r={**ok,'url':u,'resolved_url':u}
    for b in [json.dumps(base if i==0 else m).encode(),b'{}',b'{bad',b'NaN',b'1e999',b'\xff',b'\xef\xbb\xbf{}',b'{"x":1,"x":2}',b'['*5000+b']'*5000,b' '*2097153]:
        a=analyze(i,r,b,u,ident,title,'00123');assert a==inspect(i,r,b,u,ident,title,'00123')
        bc.append(dict(index=i,receipt=r,URL=u,body_hex=b.hex() if len(b)<30000 else None,oversize_spaces=len(b)>2097152,expected=a))
import tools.run_E793 as runner
saved=(runner.OUT,runner.RAW,runner.verify,runner.supervise,runner.parent_source)
drivers=[]
for name,calls_expected,stop_expected in [('complete',[0,1],None),('empty',[0],'NO_QUALIFIED_COMPONENT'),('bad_JSON',[0],'NO_QUALIFIED_COMPONENT'),('HTML',[0],'ACCESS_OR_HTML_STOP'),('transfer',[0],'TRANSFER_NOT_READY_STOP'),('timeout',[0],'CHILD_FAILED_OR_TIMEOUT'),('source_gate',[],'SOURCE_TOKEN_NOT_READY')]:
    prefix=f'results/E793/v1/synthetic_driver_{name}';(R/prefix).mkdir(exist_ok=False)
    runner.OUT=prefix+'/run';runner.RAW=prefix+'/raw';runner.verify=lambda:None;runner.parent_source=(lambda:([],fs,volume)) if name=='source_gate' else (lambda:(c,fs,volume));calls=[]
    def fake(command,launch,timeout):
        i=int(command[-1]);assert command[-2]=='--request' and i==len(calls) and 0<timeout<=120;calls.append(i);write(launch,dict(utc=now(),synthetic=True))
        if name=='timeout':return dict(utc=now(),returncode=-1,timeout=True,child_ended=True)
        plan=read(f'{runner.OUT}/{i:02d}_plan.json');r=copy.deepcopy(ok);r.update(url=plan['url'],resolved_url=plan['url']);b=json.dumps(base if i==0 else m).encode()
        if name=='empty':b=b'{"pager":{"start":1,"maxrecs":20,"total":0},"records":[]}'
        if name=='bad_JSON':b=b'{bad'
        if name=='HTML':b=b'<html>stop</html>'
        if name=='transfer':r['stream']['complete']=False
        p=f'{runner.RAW}/{i:02d}_entity.bin';(R/p).write_bytes(b);r['body_path']=p;write(f'{runner.OUT}/{i:02d}_receipt.json',r)
        return dict(utc=now(),returncode=0,timeout=False,child_ended=True)
    runner.supervise=fake
    try:runner.main()
    finally:runner.OUT,runner.RAW,runner.verify,runner.supervise,runner.parent_source=saved
    assert calls==calls_expected and read(prefix+'/run/summary.json')['stop_reason']==stop_expected
    drivers.append(dict(name=name,actual_calls=calls,expected_calls=calls_expected,expected_stop=stop_expected,summary_path=prefix+'/run/summary.json',network=False))
write('results/E793/v1/qualification.json',dict(utc=now(),status='PASS',source_free=True,no_network=True,source_cases=sc,URI_cases=uris,query_cases=qc,metadata_cases=mc,body_cases=bc,driver_cases=drivers,old_HTTP_JSON_retention_process_path_controls_reused_by_hash=True))
print(json.dumps(dict(status='PASS',sources=len(sc),URIs=len(uris),queries=len(qc),metadata=len(mc),bodies=len(bc),drivers=len(drivers))))
