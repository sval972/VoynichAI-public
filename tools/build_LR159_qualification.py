from pathlib import Path
R=Path(__file__).resolve().parents[1]
old=(R/'tools/qualify_LR156.py').read_text(encoding='utf8').replace('LR156','LR159')
prefix=old[:old.index('def fixture():')]
helpers=old[old.index('def receipt():'):old.index("same('positive'")]
suffix=old[old.index("for key,value in [('status'"):]
suffix=suffix.replace("v['id']='OTHER'","v['responseHeader']['status']=1").replace('wrongid','wrong_schema').replace("['selected_card_metadata']","['SYNTHETIC_BOUND_FIELD']").replace("'x'*10000","'x'*20000")
tests='''def book(ident='synthetic_a'):
 return dict(identifier=ident,title='The Botanical magazine; SYNTHETIC metadata',creator='Curtis, William',year=1787,mediatype='texts',volume='SYNTHETIC_UNVERIFIED')
def fixture():return dict(responseHeader={'status':0},response={'numFound':1,'start':0,'docs':[book()]})
'''+helpers+'''
from urllib.parse import parse_qsl
assert p.URLS==list(q.EXPECTED)==[io.read('data/metadata/LR159_query_seed.json')['URL']]
assert parse_qsl(p.URLS[0].split('?',1)[1])==q.PAIRS
cases.append('exact-query-encoding-and-ordered-parameters')
same('positive',receipt(),json.dumps(fixture()).encode(),True)
def test(label,v,selected,good=True):
 a=same(label,receipt(),json.dumps(v).encode(),good)
 if good:assert a['projection']['selected_identifier']==selected
 return a
test('zero-result',{'responseHeader':{'status':0},'response':{'numFound':0,'start':0,'docs':[]}},None)
for key,val in [('numFound',True),('numFound',-1),('numFound',0),('start',True),('start',1),('docs',{}),('docs',[book()]*6)]:
 v=fixture();v['response'][key]=val;test('schema-'+key+str(len(cases)),v,None,False)
for val in [True,1,None]:
 v=fixture();v['responseHeader']['status']=val;test('header-'+str(len(cases)),v,None,False)
for key,val in [('identifier','../bad'),('identifier',''),('identifier','a'*101),('mediatype','image'),('year',True),('year','1787-01-01'),('year',1788),('year',None),('title','Not matching'),('title','x'*513),('title',['Botanical magazine']*11),('creator','Not matching'),('creator',['Curtis']*11)]:
 v=fixture();v['response']['docs'][0][key]=val;test('record-'+key+str(len(cases)),v,None)
v=fixture();v['response']['docs']=[book('synthetic_b'),book('synthetic_a'),book('synthetic_b'),False];v['response']['numFound']=4;a=test('first-returned-not-reordered-duplicates',v,'synthetic_b');assert [r['reason'] for r in a['projection']['returned_records']]==['SELECTED','ELIGIBLE_NOT_SELECTED','DUPLICATE_IDENTIFIER','NOT_OBJECT']
v=fixture();v['response']['docs'][0].update(year='1787',title=['Unrelated','BOTANICAL MAGAZINE'],creator=['Other','CURTIS']);test('permitted-text-lists-year-string',v,'synthetic_a')
v=fixture();v['response']['docs'][0]['volume']='x'*5000;a=test('bounded-source-metadata',v,'synthetic_a');assert a['projection']['returned_records'][0]['metadata']['volume']=='UNKNOWN_RAW_PRESERVED_FIELD_LIMIT'
'''
with (R/'tools/qualify_LR159.py').open('x',encoding='utf8',newline='\n') as f:f.write(prefix+tests+suffix)
