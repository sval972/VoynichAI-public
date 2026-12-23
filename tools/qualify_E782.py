from pathlib import Path
from datetime import datetime,timezone
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E782_contract import query_url,choose,year1874
from tools.E782_reference import expected_query,select_records,date_qualifies
from tools.E781_contract import catalogue
from tools.E781_reference import inspect_catalogue
from tools.run_E782 import write
(R/'results/E782/v1').mkdir(parents=True,exist_ok=False)
cases=[]
for d,expected in [({},False),({'date':'1874'},True),({'year':'1874'},True),({'year':[],'date':['1874-03-01']},True),({'year':'1874','date':'1875'},False),({'year':['1874','1875']},False),({'year':'1874?'},False),({'date':'18740'},False),({'year':True},False),({'date':['1874',3]},False),({'year':'','date':'1874'},False),({'date':' 1874/10/11'},True)]:
    assert year1874(d)==date_qualifies(d)==expected;cases.append(dict(record=d,expected=expected))
def slot(docs):
    body=json.dumps(dict(responseHeader=dict(status=0),response=dict(numFound=len(docs),start=0,docs=docs))).encode();a=catalogue(body);assert a==inspect_catalogue(body);return a
def doc(i,**kw):return dict(identifier=i,title='Hermes',**kw)
scenarios=[([slot([doc('a',date='1874'),doc('b',year='1874'),doc('a',date='1874')]),slot([doc('c',date='1874'),doc('d',date='1874')])],['a','b','c']),([dict(admitted=False),slot([doc('x',date='1874'),doc('../bad',date='1874'),doc('y',date='1875'),doc('z')])],['x']),([slot([]),slot([])],[]),([slot([doc('a',year='1875'),doc('b',date='1874')]),slot([doc('a',date='1874')])],['b','a'])]
controls=[]
for slots,expected in scenarios:
    p=choose(slots);r=select_records(slots);assert p==r and p['selected']==expected;controls.append(dict(slots=slots,expected=expected,producer=p,independent=r))
urls=[query_url(i) for i in range(2)];assert urls==[expected_query(i) for i in range(2)]
for index in [True,-1,2,'0']:
    for fn in [query_url,expected_query]:
        try:fn(index)
        except ValueError:pass
        else:raise AssertionError('index')
for slots in [[],[{}],[{},{},{}]]:
    for fn in [choose,select_records]:
        try:fn(slots)
        except ValueError:pass
        else:raise AssertionError('slots')
write('results/E782/v1/exclusive_fixture.json',{'source_free':True})
for p,exc in [('results/E782/v1/exclusive_fixture.json',FileExistsError),('../outside_E782.json',ValueError)]:
    try:write(p,{})
    except exc:pass
    else:raise AssertionError('path')
write('results/E782/v1/qualification.json',dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',source_free=True,no_network=True,date_cases=cases,selection_cases=controls,query_urls=urls,invalid_query_indices=4,invalid_slot_counts=3,path_controls=2,reused_E781_qualification='results/E781/v1/qualification.json'))
print('PASS:12date/4selection/2exactquery/4invalidindex/3invalidslot/2path controls; unchanged E781 gates separately reused')
