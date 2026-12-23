from pathlib import Path
def create(name,text):
    p=Path('tools')/name;assert not p.exists();p.write_text(text,encoding='utf8')
s=Path('tools/run_E447_reference_registration.py').read_text(encoding='utf8').replace('E447','E453')
s=s.replace('from tools.E453_reference_frames import preprocess','from tools.E447_reference_frames import preprocess\nfrom tools.E453_working_eligibility import build_masks\nfrom src.imaging.eligible_affine_registration import prepare_pair')
s=s.replace('import prepare_pair,evaluate,apply','import evaluate,apply')
s=s.replace("'tests.test_E453_reference_frames'","'tests.test_eligible_affine_registration','tests.test_E453_working_eligibility','tests.test_E453_mask_audit'").replace('Ran 13 tests','Ran 23 tests').replace('PASS_13_FIXTURES','PASS_23_FIXTURES')
old="bundle=prepare_pair(*images)";assert old in s
new="""support=np.load(p['reference_support_source'],allow_pickle=False);nominal=load(p['nominal_reference_center_map'])['matrix_estimated_float'];masks,geometry=build_masks(support,frames[0]['working_size'],frames[1]['working_size'],p['target_context']['box'],nominal,p['target_margin_original_pixels'])
for key,mask in masks.items():np.save(o/(key+'.npy'),mask)
dump(o/'eligibility_geometry.json',geometry)
bundle=prepare_pair(*images,masks['source_mask'],masks['target_mask'])"""
s=s.replace(old,new);create('run_E453_native_eligible_registration.py',s)
s=Path('tools/verify_E447_reference_registration.py').read_text(encoding='utf8').replace('E447','E453').replace('Ran 13 tests','Ran 23 tests').replace('E453_REFERENCE_REGISTRATION','E453_NATIVE_ELIGIBLE_REGISTRATION')
s=s.replace('from src.imaging.affine_frame_registration import prepare_pair','from src.imaging.eligible_affine_registration import prepare_pair\nfrom tools.E453_mask_audit import audit_masks')
s=s.replace('replay=prepare_pair(*arrays)',"mask_audit=audit_masks(p,frames,o);source_mask=np.load(o/'source_mask.npy',allow_pickle=False);target_mask=np.load(o/'target_mask.npy',allow_pickle=False);replay=prepare_pair(*arrays,source_mask,target_mask)")
needle='assert set(b)==set(replay)';assert needle in s
s=s.replace(needle,needle+"""
for role,eligibility in [('source',source_mask),('target',target_mask)]:
    records=b[role+'_all_candidate_records'];eligible=[]
    for i,candidate_record in enumerate(records):
        x,y=candidate_record[:2];ix=math.floor(x+.5);iy=math.floor(y+.5)
        if 0<=ix<eligibility.shape[1] and 0<=iy<eligibility.shape[0] and eligibility[iy,ix]:eligible.append(i)
    expected=sorted(eligible,key=lambda i:(-records[i,4],records[i,5],records[i,0],records[i,1],records[i,2],records[i,3],records[i,6],i))[:3000]
    assert expected==b[role+'_selected_candidate_indices'].tolist()
    assert np.array_equal(records[expected,:2],b[role+'_points'])
""")
s=s.replace("status='pass',N1=summary['N1']","status='pass',mask_audit=mask_audit,N1=summary['N1']")
create('verify_E453_native_eligible_registration.py',s)
s=Path('tools/freeze_E447_outputs.py').read_text(encoding='utf8').replace('E447','E453');create('freeze_E453_outputs.py',s)
print('E453 entrypoints derived; prior runs unchanged')
