from pathlib import Path
from datetime import datetime,timezone
import json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E788_contract import query_url,lead,choose
from tools.E788_reference import expected_query,lead as reference_lead,select_records
from tools.run_E788 import write
(R/'results/E788/v1').mkdir(parents=True,exist_ok=False)
serial=dict(title='Korrespondenzblatt Stenographie')
cases=[]
for m,e in [(dict(title='Stenograph Mittelalter'),True),(dict(title='Zwei Stenographiesysteme des späteren Mittelalters'),True),(dict(title='Stenographiesysteme'),False),(dict(title=['Stenograph Mittelalter',2]),False),(dict(title='STENOGRAPH MITTELALTER'),True),(dict(title='stenograph mittel-alter'),False),(dict(title='Hermes'),False),(serial,False)]+[({**serial,'volume':v},e) for v,e in [(57,True),(67,True),('57',True),('67',True),([57,'67'],True),([57,68],False),(True,False),(57.0,False),('057',False),(' 57',False),('LVII',False),([],False),(None,False)]]+[({**serial,'year':y},e) for y,e in [(1912,True),('1912',True),(True,False),('1912?',False),(1913,False)]]+[({**serial,'volume':57,'year':1913},True),({**serial,'year':1912,'date':'1913'},False),({**serial,'date':'1912-01'},True)]:
    assert lead(m)==reference_lead(m)==e,(m,e);cases.append(dict(record=m,expected=e))
def d(i,**kw):return dict(identifier=i,title='Stenograph Mittelalter',**kw)
def slot(ds):return dict(admitted=True,docs=ds)
selection=[]
for ss,e in [([slot([d('a'),d('b'),d('c'),d('d')]),slot([d('a')]),slot([])],['a','b','c']),([slot([d('bub_gb_PHEVAAAAYAAJ'),d('hufigkeitswrter00kaedgoog')]),slot([d('a')]),slot([])],['a']),([slot([d('../bad'),dict(identifier='x',title='Hermes'),3]),slot([]),slot([])],[]),([dict(admitted=False),slot([d('a')]),slot([d('b'),d('a')])],['a','b']),([slot([dict(identifier='a',title='Korrespondenzblatt Stenographie',volume=67,year=1913)]),slot([]),slot([])],['a'])]:
    a=choose(ss);b=select_records(ss);assert a==b and a['selected']==e;selection.append(dict(slots=ss,expected=e,producer=a,independent=b))
urls=[query_url(i) for i in range(3)];assert urls==[expected_query(i) for i in range(3)]
for bad in [True,-1,3,'0']:
    for fn in (query_url,expected_query):
        try:fn(bad)
        except ValueError:pass
        else:raise AssertionError('query index')
for ss in [[],[{}],[{},{}],[{},{},{},{}]]:
    for fn in (choose,select_records):
        try:fn(ss)
        except ValueError:pass
        else:raise AssertionError('slots')
write('results/E788/v1/exclusive_fixture.json',dict(no_network=True))
for p,exc in [('results/E788/v1/exclusive_fixture.json',FileExistsError),('../outside_E788.json',ValueError)]:
    try:write(p,{})
    except exc:pass
    else:raise AssertionError('path')
old=json.loads((R/'results/E787/v1/qualification.json').read_text())
write('results/E788/v1/qualification.json',dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',no_network=True,source_free=True,lead_cases=cases,selection_cases=selection,query_urls=urls,target_cases=old['target_cases'],json_cases=old['json_cases'],reused_identity_json_fixtures='E787',invalid_query_indices=4,invalid_slot_counts=4,path_controls=2,limits='Finite source-free controls, no external review'))
print(f'PASS:{len(cases)}lead/5selection/3URI/invalidindex+slot+path; reused30identity/12JSON records, no network')
