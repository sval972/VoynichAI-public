from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1089_io as old
from tools.E1089_companion_v1 import eligible,gated,actual
from tools.E1091_qualification_helpers import reject
old.guard('OP_E1089_companion_definition_v1');checks=0;root='results/E1089_companion/v1/qualification';old.local(root).mkdir(parents=True,exist_ok=False)
def check(v):
    global checks
    assert v;checks+=1
s=dict(source='OWNED',source_bytes=1,source_SHA256='a'*64,expected_page_count=2,physical_PDF_page=2,unique_font_cap=128);a=dict(P0='PASS_SCOPED_PROVENANCE',primary=True,complete_contracts_identical=True,all_owned_children_ended=True,source_identity_after=True,status='TWO_COMPLETE_SUPPORTED_GRAPH_CONTRACTS_AGREE',projection=dict(graph_profile_supported=True,all_declared_fonts_supported=True,page_count=2,physical_PDF_page=2,font_records=[dict(xref=17,classification='STANDARD_FONT_SUBSTITUTE_DECLARED')]))
o={k:a[k]for k in ['P0','status','primary','all_owned_children_ended']};o['is_original_P0_partial']=False;r=dict(status='COMPLETE',whole_original_saved_before_display=True,exact_whole_bytes_received=True,original_SHA256='b'*64);calls=[]
check(gated(s,s,a,o,r,lambda:calls.append('OWNED_FAKE_ONLY'))is None and calls==['OWNED_FAKE_ONLY'])
for count in [0,1,8,128]:
    z=copy.deepcopy(a);z['projection']['font_records']=[dict(xref=i+1,classification='EMBEDDED_FONT_PROGRAM_DECLARED')for i in range(count)];check(eligible(s,s,z,o,r))
mutants=[]
for target,key,value in [('a','primary',None),('a','primary',1),('a','complete_contracts_identical',False),('a','all_owned_children_ended',1),('a','source_identity_after',False),('o','primary',None),('o','is_original_P0_partial',True),('r','status','NOT_VERIFIED'),('r','exact_whole_bytes_received',1),('r','whole_original_saved_before_display',False),('r','original_SHA256','G'*64),('s','source_SHA256','0'*64),('s','source_bytes',True),('s','physical_PDF_page',True),('s','expected_page_count',True),('s','unique_font_cap',True)]:
    vals=[copy.deepcopy(v)for v in [s,a,o,r]];vals[['s','a','o','r'].index(target)][key]=value;mutants.append(vals)
for key,value in [('graph_profile_supported',False),('all_declared_fonts_supported',False),('page_count',True),('font_records',[dict(xref=True,classification='STANDARD_FONT_SUBSTITUTE_DECLARED')]),('font_records',[dict(xref=1,classification='UNSUPPORTED_FONT_PROFILE')]),('font_records',[dict(xref=1,classification='EMBEDDED_FONT_PROGRAM_DECLARED')]*2),('font_records',[dict(xref=i+1,classification='EMBEDDED_FONT_PROGRAM_DECLARED')for i in range(129)])]:
    vals=[copy.deepcopy(v)for v in [s,a,o,r]];vals[1]['projection'][key]=value;mutants.append(vals)
for vals in mutants:
    count=len(calls);left,aa,oo,rr=vals;check(reject(lambda:gated(s,left,aa,oo,rr,lambda:calls.append('MUST_NOT_RUN'))));check(len(calls)==count)
proof=actual(False);check(proof['source_graph_APIs_rerun']==proof['source_or_image_callbacks_invoked']==0)
old.write(root+'/owned_fake_callback_receipt.json',dict(calls=calls,all_refused_cases_source_callbacks=0,source_or_image_callbacks=0,real_completed_metadata_proof_checked_without_source_graph_rerun=True))
paths=['tools/E1089_companion_v1.py','tools/prepare_E1089_companion_definition_OP.py','tools/qualify_E1089_companion_OP.py','data/metadata/E1089_companion_definition_v1.json',root+'/owned_fake_callback_receipt.json']
old.write('data/metadata/E1089_companion_qualification_v1.json',dict(utc=old.now(),status='PASS',checks=checks,fake_callbacks_only=True,source_graph_APIs_rerun=0,old_font_raster_image_callbacks=0,bindings={p:old.sha(p)for p in paths}));print('E1089 generic companion eligibility/None/type/hash preconditions/fake-zero-callback checks PASS; metadata links only, no source/image calls.')
