import copy,hashlib
from tools.E985_notes_A import check as A
from tools.E985_notes_B import check as B
def qualify():
 text='metadata archive producer metadata';d=dict(source_SHA256=hashlib.sha256(text.encode()).hexdigest(),claims=[],observations=['Owned fixture.'],inferences=[],unknowns=['Owned uncertainty.'],public_native_example_or_membership_unclear=False,source_record_correspondence_visible=True,editorial_transformations_explicit=True,physical_abbreviation_links_documented=True)
 for field,lit in [('CORRESPONDENCE','metadata'),('TRANSFORM','archive'),('PHYSICAL','producer')]:
  lo=text.index(lit);d['claims'].append(dict(field=field,literal=lit,start=lo,end=lo+len(lit),interpretation='Owned interpretation only.',confidence='HIGH'))
 cases=[]
 def test(name,t,v,bad=False):
  results=[]
  for f in [A,B]:
   try:results.append(f(t,copy.deepcopy(v)))
   except(ValueError,TypeError,KeyError,UnicodeError):results.append(None)
  assert results[0]==results[1]and(results[0]is None if bad else results[0]is not None),name;cases.append(name)
 test('positive explicit repeated literal',text,d)
 for value in [False,None]:
  v=copy.deepcopy(d);v['claims']=[]
  for key in ['source_record_correspondence_visible','editorial_transformations_explicit','physical_abbreviation_links_documented']:v[key]=value
  test('manual '+str(value),text,v)
 v=copy.deepcopy(d);v['public_native_example_or_membership_unclear']=True;test('public quarantine',text,v)
 for name,mut in [('bool index',lambda v:v['claims'][0].update(start=True)),('wrong span',lambda v:v['claims'][0].update(start=1)),('missing claim field',lambda v:v['claims'][0].pop('end')),('bad hash',lambda v:v.update(source_SHA256='0'*64)),('duplicate',lambda v:v['claims'].append(copy.deepcopy(v['claims'][0]))),('unknown field',lambda v:v['claims'][0].update(field='NATIVE_TRUTH')),('integer verdict',lambda v:v.update(source_record_correspondence_visible=1)),('unsupported positive',lambda v:v.update(claims=[])),('bad note',lambda v:v.update(observations=[False])),('extra root',lambda v:v.update(extra=True)),('surrogate note',lambda v:v.update(unknowns=['\ud800']))]:
  v=copy.deepcopy(d);mut(v);test(name,text,v,True)
 for n in [25,26]:
  t=' '.join('x'for _ in range(n));v=copy.deepcopy(d);v['source_SHA256']=hashlib.sha256(t.encode()).hexdigest();v['claims']=[dict(field='UNCERTAINTY',literal=t,start=0,end=len(t),interpretation='Owned.',confidence='LOW')]
  for key in ['source_record_correspondence_visible','editorial_transformations_explicit','physical_abbreviation_links_documented']:v[key]=False
  test('words '+str(n),t,v,n>25)
 return dict(status='PASS',cases=cases,one_owned_annotation_two_mechanical_validators=True,no_semantic_truth_certified=True)
