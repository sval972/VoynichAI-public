from pathlib import Path
def create(name,text):
    p=Path('tools')/name;assert not p.exists();p.write_text(text,encoding='utf8')
s=Path('tools/run_E441_source_free_registration.py').read_text(encoding='utf8').replace('E441','E452').replace('E452_OpenCV_runtime_v1.json','E441_OpenCV_runtime_v1.json')
s=s.replace('from tools.E452_synthetic_frames import cases','from tools.E452_eligible_frames import cases')
s=s.replace('from src.imaging.affine_frame_registration import prepare_pair,evaluate,apply','from src.imaging.affine_frame_registration import evaluate,apply\nfrom src.imaging.eligible_affine_registration import prepare_pair')
s=s.replace("'tests.test_affine_frame_registration'","'tests.test_affine_frame_registration','tests.test_eligible_affine_registration'").replace('Ran 8 tests','Ran 15 tests').replace('PASS_8_FIXTURES','PASS_15_FIXTURES')
s=s.replace('for name,source,target,true,positive in cases():','for name,source,target,source_mask,target_mask,true,positive in cases():')
s=s.replace('bundle=prepare_pair(source,target)',"np.save(r/'source_mask.npy',source_mask);np.save(r/'target_mask.npy',target_mask);bundle=prepare_pair(source,target,source_mask,target_mask)")
create('run_E452_eligible_registration.py',s)
s=Path('tools/verify_E446_partial_registration.py').read_text(encoding='utf8').replace('E446','E452').replace('Ran 13 tests','Ran 15 tests').replace('E452_PARTIAL_REGISTRATION','E452_ELIGIBLE_REGISTRATION')
s=s.replace('from src.imaging.affine_frame_registration import prepare_pair','from src.imaging.eligible_affine_registration import prepare_pair')
old="with Image.open(r/'raw_reference.png') as im:raw=np.asarray(im).copy()\n    assert np.array_equal(source,255-raw)\n    replay=prepare_pair(source,target)"
assert old in s
new="""source_mask=np.load(r/'source_mask.npy',allow_pickle=False);target_mask=np.load(r/'target_mask.npy',allow_pickle=False)
    assert source_mask.shape==source.shape and target_mask.shape==target.shape and source_mask.dtype==target_mask.dtype==bool
    replay=prepare_pair(source,target,source_mask,target_mask)"""
s=s.replace(old,new)
needle="assert set(b)==set(replay)";assert needle in s
s=s.replace(needle,needle+"""
    for role,mask in [('source',source_mask),('target',target_mask)]:
        records=b[role+'_all_candidate_records'];eligible=[]
        for i,row in enumerate(records):
            x,y=row[:2];ix=math.floor(x+.5);iy=math.floor(y+.5)
            if 0<=ix<mask.shape[1] and 0<=iy<mask.shape[0] and mask[iy,ix]:eligible.append(i)
        expected=sorted(eligible,key=lambda i:(-records[i,4],records[i,5],records[i,0],records[i,1],records[i,2],records[i,3],records[i,6],i))[:3000]
        assert expected==b[role+'_selected_candidate_indices'].tolist()
        assert np.array_equal(records[expected,:2],b[role+'_points'])
""")
create('verify_E452_eligible_registration.py',s)
s=Path('tools/freeze_E446_outputs.py').read_text(encoding='utf8').replace('E446','E452');create('freeze_E452_outputs.py',s)
print('E452 entrypoints derived, old estimators preserved')
