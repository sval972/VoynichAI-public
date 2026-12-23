from pathlib import Path
def create(name,text):
    p=Path('tools')/name;assert not p.exists();p.write_text(text,encoding='utf8')
s=Path('tools/run_E442_frozen_image_registration.py').read_text(encoding='utf8').replace('E442','E447')
s=s.replace('from tools.E447_image_frames import preprocess','from tools.E447_reference_frames import preprocess').replace("'tests.test_E447_image_frames'","'tests.test_E447_reference_frames'").replace('Ran 12 tests','Ran 13 tests').replace('PASS_12_FIXTURES','PASS_13_FIXTURES')
s=s.replace("working=preprocess(im,p['maximum_working_side'])","region=im if key=='source' else im.crop(p['target_context']['box']);regional_size=list(region.size);working=preprocess(region,p['maximum_working_side'],inverted=key=='source')")
s=s.replace("original_size=spec['size']","full_original_size=spec['size'],original_size=regional_size,target_crop_box=None if key=='source' else p['target_context']['box'],source_only_inversion=key=='source'")
s=s.replace("resized_frame_matrix(spec['size'],[working.shape[1],working.shape[0]])","resized_frame_matrix(regional_size,[working.shape[1],working.shape[0]])")
needle="original=original_frame_matrix(bundle['matrix'],frames[0]['original_size'],frames[0]['working_size'],frames[1]['original_size'],frames[1]['working_size']);base="
assert needle in s;s=s.replace(needle,needle.replace(';base=',";original[:,2]+=np.asarray(p['target_context']['box'][:2]);base="))
create('run_E447_reference_registration.py',s)
s=Path('tools/verify_E442_frozen_image_registration.py').read_text(encoding='utf8').replace('E442','E447').replace('Ran 12 tests','Ran 13 tests').replace('E447_TRAIN_IMAGE_REGISTRATION','E447_REFERENCE_REGISTRATION')
needle="w,h=im.size;L=max(w,h)";assert needle in s
s=s.replace(needle,"region=im if key=='source' else im.crop(p['target_context']['box']);w,h=region.size;L=max(w,h)")
s=s.replace("gray=im.convert('L');expected=", "gray=region.convert('L');gray=Image.fromarray(255-np.asarray(gray)) if key=='source' else gray;expected=")
needle="assert frames[0]['working_size']==[1536,1512] and frames[1]['working_size']==[1536,1408]";assert needle in s
s=s.replace(needle,"assert frames[0]['working_size']==[1536,1515] and frames[1]['original_size']==p['target_context']['size']")
needle=";assert np.allclose(matrix['original_source_to_target_affine_matrix'],original";assert needle in s
s=s.replace(needle,";original[0][2]+=p['target_context']['box'][0];original[1][2]+=p['target_context']['box'][1]"+needle)
create('verify_E447_reference_registration.py',s)
s=Path('tools/freeze_E442_outputs.py').read_text(encoding='utf8').replace('E442','E447');create('freeze_E447_outputs.py',s)
print('E447 entrypoints derived; E442 unchanged')
