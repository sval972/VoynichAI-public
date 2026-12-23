from pathlib import Path
from datetime import datetime,timezone
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E783_contract import query_url,choose,target_evidence
from tools.E783_reference import expected_query,select_records,target_evidence as reference_target
from tools.E781_contract import catalogue
from tools.E781_reference import inspect_catalogue
from tools.run_E783 import write
(R/'results/E783/v1').mkdir(parents=True,exist_ok=False)
cases=[]
for d,expected in [({},False),({'date':'1873'},True),({'year':1874},True),({'year':True},False),({'volume':8},True),({'volume':' VIII '},True),({'volume':['8','VIII']},True),({'volume':['8','9']},False),({'volume':8,'year':1960},True),({'volume':8,'year':True},True),({'year':[1873,'1874']},True),({'year':[1873,1875]},False),({'date':['1873',3]},False),({'date':'18730'},False),({'date':'1874?'},True),({'volume':False,'year':1873},True)]:
    assert target_evidence(d)==reference_target(d)==expected;cases.append(dict(record=d,expected=expected))
def slot(docs):
    body=json.dumps(dict(responseHeader=dict(status=0),response=dict(numFound=len(docs),start=0,docs=docs))).encode();a=catalogue(body);assert a==inspect_catalogue(body);return a
def doc(i,**kw):return dict(identifier=i,title='Hermes',**kw)
scenarios=[([slot([doc('a',volume='8'),doc('b',year=1873),doc('a',volume=8)]),slot([doc('c',date='1874'),doc('d',date='1873')])],['a','b','c']),([dict(admitted=False),slot([doc('x',date='1873'),doc('../bad',volume=8),doc('y',date='1875'),doc('z')])],['x']),([slot([]),slot([])],[]),([slot([doc('a',year='1875'),doc('b',volume=8)]),slot([doc('a',date='1873')])],['b','a'])]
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
write('results/E783/v1/exclusive_fixture.json',{'source_free':True})
for p,exc in [('results/E783/v1/exclusive_fixture.json',FileExistsError),('../outside_E783.json',ValueError)]:
    try:write(p,{})
    except exc:pass
    else:raise AssertionError('path')
write('results/E783/v1/qualification.json',dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',source_free=True,no_network=True,target_cases=cases,selection_cases=controls,query_urls=urls,invalid_query_indices=4,invalid_slot_counts=3,path_controls=2,reused_E781_qualification='results/E781/v1/qualification.json',limitations='Literal leading-year criterion also accepts punctuation after year; leads only, not historical-date certification'))
print('PASS:16target/4selection/2exactquery/4invalidindex/3invalidslot/2path controls; source-free')
