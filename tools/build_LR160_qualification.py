from pathlib import Path
R=Path(__file__).resolve().parents[1]
old=(R/'tools/qualify_LR156.py').read_text(encoding='utf8').replace('LR156','LR160')
prefix=old[:old.index('def fixture():')];helpers=old[old.index('def receipt():'):old.index("same('positive'")];suffix=old[old.index("for key,value in [('status'"):]
suffix=suffix.replace("v['id']='OTHER'","v['metadata']['identifier']='OTHER'").replace("['selected_card_metadata']","['SYNTHETIC_BOUND_FIELD']").replace("'x'*10000","'x'*20000")
tests='''def pdf(name='SYNTHETIC.pdf'):
 return dict(name=name,source='original',format='Text PDF',size='12345',md5='a'*32,sha1='b'*40)
def fixture():return dict(metadata={'identifier':p.ID,'title':'SYNTHETIC metadata only'},files=[pdf()],files_count=1)
'''+helpers+'''
same('positive',receipt(),json.dumps(fixture()).encode(),True)
def test(label,v,selected=True,ready=True):
 a=same(label,receipt(),json.dumps(v).encode(),ready)
 if ready:assert (a['projection']['selected_original_PDF']is not None)==selected
 return a
for key,val in [('files',[]),('files',[False]),('files',[{'name':None}]),('files',[pdf(),pdf()]),('files_count',True),('files_count','1'),('files_count',2)]:
 v=fixture();v[key]=val;test('schema-'+key+str(len(cases)),v,False,False)
v=fixture();v['metadata']['identifier']='OTHER';test('wrong-item',v,False,False)
v=fixture();del v['files_count'];test('filecount-absent',v)
for name in ['../SYNTHETIC.pdf','/SYNTHETIC.pdf','a/b.pdf','a\\\\b.pdf','é.pdf','a'*157+'.pdf','.hidden.pdf','']:
 v=fixture();v['files'][0]['name']=name;test('unsafe-candidate-'+str(len(cases)),v,False)
for name in ['SYNTHETIC.PDF','a'*156+'.pdf']:
 v=fixture();v['files'][0]['name']=name;test('valid-candidate-name-'+str(len(cases)),v)
for key,val in [('source','derivative'),('source',True),('format','PDF'),('md5','A'*32),('md5',None),('sha1','A'*40),('sha1','b'*39),('sha1',None)]:
 v=fixture();v['files'][0][key]=val;test('descriptor-'+key+str(len(cases)),v,False)
for amount,valid in [(1,True),(268435456,True),(268435457,False),(True,False),(1.0,False),(0,False),(-1,False),('123',True),('000123',True),('268435456',True),('268435457',False),('0',False),('+1',False),(' 1',False),('١',False),('0'*5000+'1',True),('9'*5000,False)]:
 v=fixture();v['files'][0]['size']=amount;test('size-'+str(len(cases)),v,valid)
for key,val,atroot in [('is_dark',True,True),('access-restricted-item',True,False),('access-restricted-item','true',False)]:
 v=fixture();(v if atroot else v['metadata'])[key]=val;test('restriction-'+str(len(cases)),v,False)
v=fixture();v['metadata']['access-restricted-item']='UNKNOWN_SOURCE_VALUE';a=test('restriction-unknown-not-clearance',v);assert a['projection']['restrictions_absent_or_other_not_clearance']
v=fixture();v['files']=[{**pdf('derivative.pdf'),'source':'derivative'},pdf('z_first.pdf'),pdf('a_later.pdf')];v['files_count']=3;a=test('first-returned-eligible-no-derivative-fallback',v);assert a['projection']['selected_original_PDF']['name']=='z_first.pdf' and len(a['projection']['PDF_descriptors'])==3
v=fixture();v['files']=[pdf(str(i)+'.pdf') for i in range(16)];v['files_count']=16;test('PDF16',v)
v['files'].append(pdf('16.pdf'));v['files_count']=17;test('PDF17-refused-not-truncated',v,False,False)
v=fixture();v['files'] += [dict(name=str(i)+'_scandata.xml',format='Scandata') for i in range(16)];v['files_count']=17;a=test('scandata16',v);assert len(a['projection']['scandata_descriptors'])==16
v['files'].append(dict(name='16_scandata.xml',format='Scandata'));v['files_count']=18;test('scandata17-refused',v,False,False)
v=fixture();v['metadata']['description']='x'*5000;v['metadata']['volume']=None;a=test('bounded-missing-vs-null-fields',v);assert a['projection']['metadata']['description']=='UNKNOWN_RAW_PRESERVED_FIELD_LIMIT' and a['projection']['metadata']['volume']is None and a['projection']['metadata']['date']=='UNKNOWN_MISSING_FIELD'
'''
with (R/'tools/qualify_LR160.py').open('x',encoding='utf8',newline='\n') as f:f.write(prefix+tests+suffix)
