"""Independent link and locator known-answer/countercase qualification, no source."""
from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E910_io as io,E910_contract as A,E910_reference as B
root=io.BASE+'/qualification/links';io.local(root).mkdir(parents=True,exist_ok=False);cases=[]
def row(n=9):
 return dict(PDF_page=n,view_status='COMPLETE',printed_page_labels=[],content_types=['BLANK'],visible_literals=[],
 plate_or_plant_image_visible='NO',plant_label_visible='NO',observations=['Owned synthetic record, not a source observation.'],
 inferences=[],unknowns=[],botanical_specimen_visible='NO',incidental_graphic_visible='NO',pair_claims=[],documented_locators=[])
def lit(text='SYNTHETIC PLANT',role='PLANT_LABEL'):return dict(text=text,role=role,confidence='HIGH',basis='PRINTED_PUBLICATION')
def claim(ip=9,np=9,idx=0):
 return dict(image_page=ip,name_page=np,name_literal_index=idx,image_plate_literal_index=None,name_plate_literal_index=None,
 link_basis='SAME_FRAME_PRINTED_CAPTION',confidence='HIGH',statement='Owned synthetic direct-caption assertion; no real visual truth.')
def fixture():
 rs=[row(n)for n in range(9,25)];rs[0].update(content_types=['BOTANICAL_PLATE'],botanical_specimen_visible='YES',plate_or_plant_image_visible='YES',plant_label_visible='YES',visible_literals=[lit()],pair_claims=[claim()]);return rs
def check(name,mut=None,pair=1,loc=0,pred=True):
 rs=fixture()
 if mut:mut(rs)
 for r in rs:assert A.observation(r,r['PDF_page'])and B.observation(r,r['PDF_page'])
 a=A.inventory(rs);b=B.inventory(rs);assert a==b,name
 assert a['eligible_pair_count']==pair and a['eligible_locator_count']==loc and a['primary_prediction_pass']is pred,name
 cases.append(dict(name=name,eligible_pairs=pair,eligible_locators=loc,prediction=pred,pass_=True));return a
check('direct_caption')
check('complete_no_pair',lambda rs:rs[0].__setitem__('pair_claims',[]),pair=0,pred=False)
for key,val,reason in [('botanical_specimen_visible','NO','SPECIMEN_NOT_CONFIRMED'),('botanical_specimen_visible','UNKNOWN','SPECIMEN_NOT_CONFIRMED'),('plant_label_visible','NO','PLANT_LABEL_PRESENCE_NOT_CONFIRMED')]:
 a=check('visibility_'+key+val,lambda rs,k=key,v=val:rs[0].__setitem__(k,v),pair=0,pred=False);assert a['pair_claims'][0]['reason']==reason
check('seal_only',lambda rs:rs[0].update(botanical_specimen_visible='NO',incidental_graphic_visible='YES'),pair=0,pred=False)
check('link_medium',lambda rs:rs[0]['pair_claims'][0].__setitem__('confidence','MEDIUM'),pair=0,pred=False)
for key,val in [('confidence','LOW'),('basis','STAMP_OR_HANDWRITING'),('role','CONTENTS_LOCATOR')]:
 check('literal_'+key,lambda rs,k=key,v=val:rs[0]['visible_literals'][0].__setitem__(k,v),pair=0,pred=False)
for key,val in [('image_page',8),('image_page',25),('image_page',10),('name_page',8),('name_page',10),('name_literal_index',99)]:
 check('bad_reference_'+key+str(val),lambda rs,k=key,v=val:rs[0]['pair_claims'][0].__setitem__(k,v),pair=0,pred=False)
check('sameframe_plate_refs_not_allowed',lambda rs:rs[0]['pair_claims'][0].__setitem__('image_plate_literal_index',0),pair=0,pred=False)
def shared(rs):
 rs[0].update(plant_label_visible='NO',visible_literals=[lit('PLATE I','PLATE_IDENTIFIER')],pair_claims=[])
 rs[1].update(plant_label_visible='YES',visible_literals=[lit(),lit('PLATE I','PLATE_IDENTIFIER')],pair_claims=[dict(claim(9,10),link_basis='EXACT_SHARED_PRINTED_PLATE_IDENTIFIER',image_plate_literal_index=0,name_plate_literal_index=1)])
check('shared_exact_ID',shared)
for val in ['plate i','PLATE 1','PLATE I ']:
 def mutate(rs,v=val):shared(rs);rs[1]['visible_literals'][1]['text']=v
 check('shared_mismatch_'+val,mutate,pair=0,pred=False)
def unmatched(rs):shared(rs);rs[1]['visible_literals'][1]['confidence']='MEDIUM'
check('shared_id_medium',unmatched,pair=0,pred=False)
a=check('duplicate_retained',lambda rs:rs[0]['pair_claims'].append(copy.deepcopy(rs[0]['pair_claims'][0])))
assert a['pair_claims'][1]['reason']=='DUPLICATE_LINK_RETAINED'
def earlier_image_later_record(rs):
 rs[0]['pair_claims']=[];rs[2]['pair_claims']=[claim(9,9)]
check('claim_recorded_after_both_views',earlier_image_later_record)
def order(rs):
 rs[0]['pair_claims']=[];rs[1].update(botanical_specimen_visible='YES',plant_label_visible='YES',visible_literals=[lit('SECOND')],pair_claims=[claim(10,10)])
 rs[2]['pair_claims']=[claim(9,9)]
a=check('image_source_order_not_claim_order',order,pair=2);assert a['selected_pair']['claim']['image_page']==9
def locator(rs):
 rs[0]['pair_claims']=[];rs[1]['visible_literals']=[lit('SYNTHETIC ENTRY — PLATE 7','CONTENTS_LOCATOR')]
 rs[1]['documented_locators']=[dict(literal_index=0,target_kind='PRINTED_PLATE',target_literal='7',confidence='HIGH',interpretation_note='Printed reference only; no PDF offset.')]
check('locator_not_pair_rescue',locator,pair=0,loc=1,pred=False)
for key,val in [('target_literal','8'),('confidence','LOW'),('target_kind','OTHER'),('literal_index',99)]:
 def mutate(rs,k=key,v=val):locator(rs);rs[1]['documented_locators'][0][k]=v
 check('locator_bad_'+key,mutate,pair=0,pred=False)
def locator_low(rs):locator(rs);rs[1]['visible_literals'][0]['confidence']='MEDIUM'
check('locator_literal_medium',locator_low,pair=0,pred=False)
def partial(rs):rs[-1]['view_status']='PARTIAL'
check('incomplete_window_unassessed',partial,pred=None)
check('missing_last_unassessed',lambda rs:rs.pop(),pred=None)
for key,val in [('botanical_specimen_visible',True),('pair_claims',None),('documented_locators',{}),('incidental_graphic_visible','maybe')]:
 rs=fixture();rs[0][key]=val
 assert not B.observation(rs[0],9)
 try:A.observation(rs[0],9)
 except (ValueError,TypeError,KeyError):pass
 else:raise AssertionError(key)
 cases.append(dict(name='schema_'+key,pass_=True))
for key,val in [('image_page',True),('name_literal_index',-1),('confidence','CERTAIN'),('statement','')]:
 rs=fixture();rs[0]['pair_claims'][0][key]=val
 assert not B.observation(rs[0],9)
 try:A.observation(rs[0],9)
 except (ValueError,TypeError,KeyError):pass
 else:raise AssertionError(key)
 cases.append(dict(name='pair_schema_'+key,pass_=True))
io.write(root+'/qualification.json',dict(utc=io.now(),status='PASS',source_free=True,cases=cases,no_actual_source_or_visual_claim=True))
print('E910 independent link/locator schema and countercases PASS.')
