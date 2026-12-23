from pathlib import Path
from datetime import datetime,timezone
import json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E787_contract import query_url,title_lead,catalogue,choose,target,metadata
from tools.E787_reference import expected_query,lead,inspect_catalogue,select_records,identity_evidence,inspect_metadata
from tools.run_E787 import write
(R/'results/E787/v1').mkdir(parents=True,exist_ok=False)
titles=[('Zwei Stenographiesysteme des späteren Mittelalters',True),('STENOGRAPH MITTELALTER',True),(['other','Korrespondenzblatt für Stenographie'],True),(['Stenographiesystem',4],False),(None,False),('Hermes',False),('Korrespondenzblatt',False),('Mentz',False),('stenograph mittel-alter',False),('stenographiesystem',True),('stenograph mittelalter',True),([],False)]
for v,e in titles:assert title_lead(v)==lead(v)==e
base=dict(title='Zwei Stenographiesysteme des späteren Mittelalters',creator='Mentz, Arthur',year='1912')
cases=[]
for change,expected in [({},'WORK_METADATA_ONLY'),({'year':1912},'WORK_METADATA_ONLY'),({'year':['1912',1912]},'WORK_METADATA_ONLY'),({'date':'1912-01-01'},'WORK_METADATA_ONLY'),({'date':'1913'},'LEAD_OR_UNKNOWN'),({'year':True},'LEAD_OR_UNKNOWN'),({'year':1913},'LEAD_OR_UNKNOWN'),({'year':'1912?'},'LEAD_OR_UNKNOWN'),({'year':' 1912'},'LEAD_OR_UNKNOWN'),({'year':None},'LEAD_OR_UNKNOWN'),({'year':[]},'LEAD_OR_UNKNOWN'),({'date':[]},'LEAD_OR_UNKNOWN'),({'date':1912},'LEAD_OR_UNKNOWN'),({'date':'19120'},'LEAD_OR_UNKNOWN'),({'date':'1912?'},'WORK_METADATA_ONLY'),({'year':1912.0},'LEAD_OR_UNKNOWN'),({'creator':'Mentzian'},'LEAD_OR_UNKNOWN'),({'creator':['A','MENTZ']},'WORK_METADATA_ONLY'),({'creator':['Mentz',5]},'LEAD_OR_UNKNOWN'),({'title':'Zwei Stenographie-systeme Mittelalter'},'LEAD_OR_UNKNOWN'),({'title':['other',base['title']]},'WORK_METADATA_ONLY'),({'title':[base['title'],None]},'LEAD_OR_UNKNOWN'),({'year':['1912','1911']},'LEAD_OR_UNKNOWN'),({'date':['1912-01','unknown']},'LEAD_OR_UNKNOWN'),({'year':'１９１２'},'LEAD_OR_UNKNOWN')]:
    m={**base,**change};p=target(m);r=identity_evidence(m);assert p==r and p[0]==expected,(m,p,r);cases.append(dict(record=m,expected=expected,producer=p))
serial=dict(title='Korrespondenzblatt für Stenographie',creator='Verein Dresden',date='1912')
for change,e in [({},'DRESDEN_SERIAL_CONTAINER_METADATA_ONLY'),({'creator':'Verein'},'LEAD_OR_UNKNOWN'),({'creator':None,'publisher':'Dresden'},'DRESDEN_SERIAL_CONTAINER_METADATA_ONLY'),({'year':'1911'},'LEAD_OR_UNKNOWN'),({'date':'1913'},'LEAD_OR_UNKNOWN')]:
    m={**serial,**change};p=target(m);assert p==identity_evidence(m) and p[0]==e;cases.append(dict(record=m,expected=e,producer=p))
def slot(ds):
    raw=json.dumps(dict(responseHeader=dict(status=0,params={'fixture':True}),response=dict(numFound=len(ds),start=0,docs=ds))).encode();a=catalogue(raw);assert a==inspect_catalogue(raw);return a
def d(i,t='Stenographiesystem'):return dict(identifier=i,title=t)
selection=[]
for ss,expected in [([slot([d('a'),d('b'),d('c'),d('d')]),slot([d('a'),d('e')]),slot([])],['a','b','c']),([slot([d('a','Hermes'),d('../bad'),d('x',[1,'Stenographiesystem']),4]),slot([d('b')]),slot([d('c'),d('b'),d('d')])],['b','c','d']),([slot([]),slot([]),slot([])],[]),([dict(admitted=False),slot([d('a'),d('b')]),slot([d('c')])],['a','b','c']),([slot([d('a','Hermes')]),slot([d('a')]),slot([d('a')])],['a'])]:
    p=choose(ss);r=select_records(ss);assert p==r and p['selected']==expected;selection.append(dict(slots=ss,expected=expected,producer=p,independent=r))
urls=[query_url(i) for i in range(3)];assert urls==[expected_query(i) for i in range(3)]
for bad in [True,-1,3,'0']:
    for fn in [query_url,expected_query]:
        try:fn(bad)
        except ValueError:pass
        else:raise AssertionError('index')
for ss in [[],[{}],[{},{}],[{},{},{},{}]]:
    for fn in [choose,select_records]:
        try:fn(ss)
        except ValueError:pass
        else:raise AssertionError('slots')
jsoncases=[]
raws=[b'[]',b'{"error":"x"}',b'{"success":false}',b'{"x":1,"x":2}',b'{"x":NaN}',b'{"x":1e999}',b'\xff',b'{}']
for m in [base,serial]:raws.append(json.dumps(dict(metadata={**m,'identifier':'a'},files=[dict(name='literal.pdf',format='Text PDF',md5='fixture',private='true')])).encode())
raws.extend([json.dumps(dict(metadata=dict(identifier='wrong'),files=[])).encode(),json.dumps(dict(metadata=dict(identifier='a'),files=[3])).encode()])
for raw in raws:
    a=metadata(raw,'a');b=inspect_metadata(raw,'a');assert a==b;jsoncases.append(dict(body_hex=raw.hex(),producer=a,independent=b))
for raw in [b'[]',b'{}',b'{"responseHeader":{"status":true},"response":{}}',json.dumps(dict(responseHeader=dict(status=0),response=dict(numFound=1,start=0,docs=[]))).encode(),json.dumps(dict(responseHeader=dict(status=0),response=dict(numFound=0,start=0,docs=[d('a')]))).encode()]:
    assert catalogue(raw)==inspect_catalogue(raw)
write('results/E787/v1/exclusive_fixture.json',dict(no_network=True))
for p,exc in [('results/E787/v1/exclusive_fixture.json',FileExistsError),('../outside_E787.json',ValueError)]:
    try:write(p,{})
    except exc:pass
    else:raise AssertionError('exclusive path')
write('results/E787/v1/qualification.json',dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',no_network=True,source_free=True,title_cases=titles,target_cases=cases,selection_cases=selection,query_urls=urls,json_cases=jsoncases,invalid_query_indices=4,invalid_slot_counts=4,path_controls=2,catalogue_schema_controls=5,limitations='Finite controls and separate implementations by same agent; no external review or historical truth proof'))
print('PASS:12title/30identity/5cross-query-selection/12metadata-JSON/5catalogue/3URI/invalidindex+slot+path controls, no network')
