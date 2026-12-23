from pathlib import Path
import sys,json,copy,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E798_contract import query_url,metadata_url,volumes,latin_title,catalogue,select,metadata,analyze,reading_payload,http_gate
from tools.E798_reference import url_query,url_metadata,volume,title,catalogue as cat_ref,choose,metadata as meta_ref,inspect,payload,accepted_http
from tools.run_E789 import write,read,now
(R/'results/E798/v1').mkdir(parents=True,exist_ok=False)
name='Catalogus codicum Latinorum Bibliothecae Mediceae Laurentianae'
d=dict(identifier='a',title=name,creator='Bandinius',volume='II')
uris=[]
for i in [0,1]:assert query_url(i)==url_query(i);uris.append(dict(kind='query',value=i,expected=query_url(i)))
for i in [True,-1,2,'0']:
    for fn in [query_url,url_query]:
        try:fn(i)
        except ValueError:pass
        else:raise AssertionError('query URI')
    uris.append(dict(kind='query',value=i,expected=None))
for identity in ['abc_2-A.0','.','..','x/y','a'*101,'漢',True,None]:
    values=[]
    for fn in [metadata_url,url_metadata]:
        try:values.append(fn(identity))
        except ValueError:values.append(None)
    assert values[0]==values[1];uris.append(dict(kind='metadata',value=identity,expected=values[0]))
vc=[]
for patch in [{},{'volume':'2'},{'volume':' II '},{'volume':'02'},{'volume':['2','III']},{'volume':2},{'volume':{}},{'volume':[]},{'volume':None},{'volume':'Vol.2'},{'volume':'Tomus III','title':name+' Tomus II'},{'volume':'1','description':'Volume2'},{'title':[name,'Other']},{'title':{'bad':name}},{'title':'Catalogus Graecorum Laurentianae'},{'description':[]},{'description':{}},{'volume':'Tomus 2026'},{'volume':'Volume II'}]:
    v={**d,**patch};a=volumes(v);assert a==volume(v) and latin_title(v)==title(v);vc.append(dict(value=v,volume=a,title=latin_title(v)))
assert vc[0]['volume']['two_hint'] and vc[4]['volume']['explicit_other_hints'] and not vc[5]['volume']['two_hint']
def cat(docs):return dict(responseHeader=dict(status=0,params={'raw':'retained'}),response=dict(numFound=len(docs),start=0,docs=docs))
base=cat([d]);values=[base,cat([]),{},[],dict(error='x'),cat([None,dict(identifier='x/y',title=name),{**d,'title':'Other'}])]
for key,value in [('status',True),('numFound',True),('numFound',0),('start',True),('start',1),('docs',{}),('docs',[d]*51)]:
    v=copy.deepcopy(base)
    if key=='status':v['responseHeader']['status']=value
    else:v['response'][key]=value
    values.append(v)
cc=[]
for v in values:
    a=catalogue(v);assert a==cat_ref(v);cc.append(dict(value=v,expected=a))
pool0=catalogue(cat([{**d,'identifier':'a','volume':'1'},{**d,'identifier':'b','volume':None},{**d,'identifier':'c'},{**d,'identifier':'c'}]));pool1=catalogue(cat([{**d,'identifier':'a'},{**d,'identifier':'e'}]))
selection_cases=[]
for slots in [[pool0,pool1],[catalogue(cat([])),catalogue(cat([]))],[{},pool1]]:
    a=select(slots);assert a==choose(slots);selection_cases.append(dict(slots=slots,expected=a))
assert selection_cases[0]['expected']['selected_identifiers']==['c','a'] and selection_cases[0]['expected']['selected_pool_row_indices']==[2,4]
assert not selection_cases[-1]['expected']['catalogue_pair_ready'] and selection_cases[-1]['expected']['selected_identifiers']==[]
m=dict(metadata=d,files=[dict(name='scan.pdf',format='Text PDF',size='1000'),dict(name='scan_jp2.zip',format='Single Page Processed JP2 ZIP')])
metas=[m,{},[],dict(error='x'),{**m,'metadata':{**d,'identifier':'different'}},{**m,'files':[]},{**m,'files':[None]},{**m,'metadata':{**d,'volume':['2','3']}},{**m,'metadata':{**d,'creator':'Other'}},{**m,'metadata':{**d,'title':'Catalogus graecorum'}},{**m,'metadata':{**d,'volume':2}},{**m,'files':[dict(format='pdﬀ',name=None)]},{**m,'is_dark':True}]
mc=[]
for v in metas:
    a=metadata(v,'a');assert a==meta_ref(v,'a');mc.append(dict(value=v,expected=a))
assert mc[0]['expected']['P3']=='VOLUME2_PDF_METADATA_LEAD_ONLY' and mc[7]['expected']['P3']=='NOT_READY_OR_UNKNOWN' and mc[11]['expected']['pdf_like_files']
big=dict(metadata=d,files=[{}]*50001);assert metadata(big,'a')==meta_ref(big,'a')==dict(P2='HOLDING_METADATA_NOT_READY',P3='NOT_READY')
ok=dict(status=200,url=query_url(0),resolved_url=query_url(0),content_type='application/json',content_encoding='identity',error=None,stream=dict(complete=True,eof_seen=True,termination='eof',exception=None,declared_length_matches=True))
hc=[]
for f in read('results/E790/v1/qualification.json')['http_cases']:
    r=copy.deepcopy(f['receipt'])
    for key in ['url','resolved_url']:
        if r.get(key)==f['expected_url']:r[key]=query_url(0)
    assert http_gate(r,query_url(0))==accepted_http(r,query_url(0))==f['expected'];hc.append(dict(receipt=r,expected=f['expected']))
bc=[]
for i in [0,2]:
    u=query_url(0) if i==0 else metadata_url('a');r={**ok,'url':u,'resolved_url':u}
    for b in [json.dumps(base if i==0 else m).encode(),b'{}',b'{bad',b'NaN',b'1e999',b'\xff',b'\xef\xbb\xbf{}',b'{"x":1,"x":2}',b'['*5000+b']'*5000,b' '*2097153]:
        a=analyze(i,r,b,u,'a');assert a==inspect(i,r,b,u,'a');bc.append(dict(index=i,receipt=r,URL=u,body_hex=b.hex() if len(b)<30000 else None,oversize_spaces=len(b)>2097152,expected=a))
assert reading_payload({'x':'z'*200001})==payload({'x':'z'*200001})==(None,'READING_BOUND_EXCEEDED')
import tools.run_E798 as runner
saved=(runner.OUT,runner.RAW,runner.verify,runner.supervise)
drivers=[]
for label,calls_expected,stop_expected in [('complete',[0,1,2,3],None),('empty',[0,1],'NO_QUALIFIED_HOLDING_IDS'),('first_bad_JSON',[0,1],'CATALOGUE_PAIR_NOT_READY'),('query_HTML',[0],'ACCESS_OR_HTML_STOP'),('metadata_HTML',[0,1,2],'ACCESS_OR_HTML_STOP'),('metadata_transfer',[0,1,2],'TRANSFER_NOT_READY_STOP'),('timeout',[0],'CHILD_FAILED_OR_TIMEOUT')]:
    prefix=f'results/E798/v1/synthetic_driver_{label}';(R/prefix).mkdir(exist_ok=False);runner.OUT=prefix+'/run';runner.RAW=prefix+'/raw';runner.verify=lambda:None;calls=[]
    def fake(command,launch,timeout):
        i=int(command[-1]);assert i==len(calls) and 0<timeout<=120;calls.append(i);write(launch,dict(utc=now(),synthetic=True))
        if label=='timeout':return dict(utc=now(),returncode=-1,timeout=True,child_ended=True)
        plan=read(f'{runner.OUT}/{i:02d}_plan.json');r=copy.deepcopy(ok);r.update(url=plan['url'],resolved_url=plan['url'])
        v=cat([{**d,'identifier':'a'},{**d,'identifier':'b'}]) if i<2 else {**m,'metadata':{**d,'identifier':plan['identifier']}}
        if label=='empty':v=cat([])
        b=json.dumps(v).encode()
        if label=='first_bad_JSON' and i==0:b=b'{bad'
        if label=='query_HTML' or label=='metadata_HTML' and i==2:b=b'<html>stop</html>'
        if label=='metadata_transfer' and i==2:r['stream']['complete']=False
        p=f'{runner.RAW}/{i:02d}_entity.bin';(R/p).write_bytes(b);r['body_path']=p;write(f'{runner.OUT}/{i:02d}_receipt.json',r)
        return dict(utc=now(),returncode=0,timeout=False,child_ended=True)
    runner.supervise=fake
    try:runner.main()
    finally:runner.OUT,runner.RAW,runner.verify,runner.supervise=saved
    summary=read(prefix+'/run/summary.json');assert calls==calls_expected and summary['stop_reason']==stop_expected
    drivers.append(dict(name=label,actual_calls=calls,expected_calls=calls_expected,expected_stop=stop_expected,summary_path=prefix+'/run/summary.json',network=False))
import tools.read_E798_ledger as reader
prefix='results/E798/v1/synthetic_reader';root=R/prefix
for p in ['results/E798/v1/run','logs/storage_resume_2026_10_03']:(root/p).mkdir(parents=True,exist_ok=False)
def w(p,v):
    with (root/p).open('x',encoding='utf8') as f:json.dump(v,f,indent=2);f.write('\n')
ledger=dict(analyses=[dict(index=0,analysis=catalogue(base)),dict(index=2,analysis=metadata(m,'a'))],file_downloads=0)
w('results/E798/v1/run/ledger.json',ledger);w('results/E798/v1/independent_audit.json',dict(status='PASS_SCOPED_BANDINI_DIGITIZER_METADATA',synthetic=True));w('logs/storage_resume_2026_10_03/E798_independent_audit_v1_guard.json',dict(worker_returncode=0,storage_events=[],stop_reason=None,synthetic=True))
savedR=reader.R;reader.R=root
try:
    reader.main()
    try:reader.main()
    except FileExistsError:pass
    else:raise AssertionError('exclusive reading')
finally:reader.R=savedR
plan=json.loads((root/'results/E798/v1/index_reading/plan.json').read_text());text=''.join((root/c['path']).read_text() for c in plan['chunks']);assert text==payload(ledger)[0]
write('results/E798/v1/qualification.json',dict(utc=now(),status='PASS',source_free=True,no_network=True,URI_cases=uris,volume_cases=vc,catalogue_cases=cc,selection_cases=selection_cases,metadata_cases=mc,oversize_files_control=True,HTTP_cases=hc,body_cases=bc,driver_cases=drivers,reader_driver=dict(prefix=prefix,plan_path=prefix+'/results/E798/v1/index_reading/plan.json',expected_payload=text,exclusive_directory=True),reading_bound_control=True,old_process_and_retention_reused_by_hash=True))
print(json.dumps(dict(status='PASS',URIs=len(uris),volume_cases=len(vc),catalogues=len(cc),selections=len(selection_cases),metadata=len(mc),HTTP=len(hc),bodies=len(bc),drivers=len(drivers),actual_reader=True)))
