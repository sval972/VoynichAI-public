import hashlib,copy
def qualify():
 from tools.E985_documentary_A import finish as A
 from tools.E985_documentary_B import finish as B
 from tools.E985_notes_qualification import qualify as notes_qualification
 text='Owned editorial source.';h=hashlib.sha256(text.encode()).hexdigest();positive=dict(P0='PASS_SCOPED_PROVENANCE',projection=dict(prediction_pass=True,fixed_window=dict(window_UTF8_SHA256=h)))
 notes=dict(source_SHA256=h,claims=[],observations=['Owned only.'],inferences=[],unknowns=['No physical or semantic claim.'],public_native_example_or_membership_unclear=False,source_record_correspondence_visible=None,editorial_transformations_explicit=False,physical_abbreviation_links_documented=False)
 cases=[]
 def test(name,a,status,window,present,want=None,bad=False,note=notes):
  values=[]
  for f in [A,B]:
   try:values.append(f(copy.deepcopy(a),status,window,present,lambda:copy.deepcopy(note)))
   except(ValueError,TypeError,KeyError,UnicodeError):values.append(None)
  assert values[0]==values[1],name
  if bad:assert values[0]is None,name
  else:assert values[0]['status']==want,name
  cases.append(name)
 test('complete positive',positive,'COMPLETE',text,True,'COMPLETE_DOCUMENTARY_WINDOW')
 for name,a in [('source refusal',dict(P0='PASS_SCOPED_PROVENANCE',projection=None)),('no locator',dict(P0='PASS_SCOPED_PROVENANCE',projection=dict(prediction_pass=False)))]:
  test(name,a,'COMPLETE',None,False,'COMPLETE_TECHNICAL_NO_REVIEW_WINDOW')
  def denied():raise AssertionError('No notes access allowed')
  assert A(a,'COMPLETE',None,False,denied)==B(a,'COMPLETE',None,False,denied)
  test(name+' fabricated notes',a,'COMPLETE',None,True,bad=True)
 for status in ['PARTIAL','TRUNCATED','NOT_STARTED']:test(status,positive,status,None,False,'PRESERVE_ORIGINAL_PARTIAL')
 test('metadata partial',dict(positive,P0='PARTIAL_REQUIRED_METADATA_ACTOR'),'COMPLETE',None,False,'PRESERVE_ORIGINAL_PARTIAL')
 test('missing notes',positive,'COMPLETE',text,False,bad=True);test('missing window',positive,'COMPLETE',None,True,bad=True);test('wrong window',positive,'COMPLETE','wrong',True,bad=True);test('wrong notes hash',positive,'COMPLETE',text,True,bad=True,note=dict(notes,source_SHA256='0'*64));test('partial notes',positive,'TRUNCATED',text,True,bad=True)
 return dict(status='PASS',closure_branch_cases=cases,no_notes_callbacks_on_absent_windows=True,note_mechanics=notes_qualification(),source_semantic_truth_not_qualified=True)
