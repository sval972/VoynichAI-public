from pathlib import Path
def create(name,text):
    p=Path('tools')/name;assert not p.exists();p.write_text(text,encoding='utf8')
s=Path('tools/run_E442_frozen_image_registration.py').read_text(encoding='utf8').replace('E442','E455')
s=s.replace('from tools.E455_image_frames import preprocess','from tools.E447_reference_frames import preprocess').replace("'tests.test_E455_image_frames'","'tests.test_E447_reference_frames'").replace('Ran 12 tests','Ran 13 tests').replace('PASS_12_FIXTURES','PASS_13_FIXTURES')
s=s.replace("working=preprocess(im,p['maximum_working_side'])","working=preprocess(im,p['maximum_working_side'],inverted=key=='source')")
needle="dump(o/'exposure_log.json'";assert needle in s
extra="""probes=np.asarray([(x,y) for y in [0,1187,2374] for x in [0,1205.5,2411]],dtype=float);identity_error=None if original is None else float(np.max(np.sqrt(np.sum((apply(original,probes)-probes)**2,axis=1))))
dump(o/'identity_diagnostic.json',dict(original_probe_points=probes.tolist(),maximum_identity_displacement_pixels=identity_error,N4='UNKNOWN_NO_ACCEPTED_MAP' if not accepted else ('PASS_IDENTITY_WITHIN2PIXELS' if identity_error<=2 else 'FAIL_IDENTITY_PREDICTION'),separate_from_candidate_acceptance=True))
"""
s=s.replace(needle,extra+needle);create('run_E455_whole_processed_frame.py',s)
s=Path('tools/verify_E442_frozen_image_registration.py').read_text(encoding='utf8').replace('E442','E455').replace('Ran 12 tests','Ran 13 tests').replace('E455_TRAIN_IMAGE_REGISTRATION','E455_WHOLE_PROCESSED_FRAME')
s=s.replace("gray=im.convert('L');expected=","gray=im.convert('L');gray=Image.fromarray(255-np.asarray(gray)) if key=='source' else gray;expected=")
old="assert frames[0]['working_size']==[1536,1512] and frames[1]['working_size']==[1536,1408];assert frames[1]['decoded_RGB_pixel_bytes_sha256']==load('results/E440/v1/image_binding.json')['decoded_native_mode_pixel_bytes_sha256']"
assert old in s
s=s.replace(old,"assert frames[0]['working_size']==frames[1]['working_size']==[1536,1512];assert frames[0]['decoded_RGB_pixel_bytes_sha256']==load('results/E454/v1/reference_binding.json')['pixel_bytes_sha256']")
needle="summary=load(o/'summary.json');";assert needle in s
extra="""identity=load(o/'identity_diagnostic.json');expected_error=None
if valid:
    om=matrix['original_source_to_target_affine_matrix'];errors=[]
    for x,y in identity['original_probe_points']:errors.append(math.hypot(om[0][0]*x+om[0][1]*y+om[0][2]-x,om[1][0]*x+om[1][1]*y+om[1][2]-y))
    expected_error=max(errors)
equal(identity['maximum_identity_displacement_pixels'],expected_error);assert identity['N4']==('UNKNOWN_NO_ACCEPTED_MAP' if not accepted else ('PASS_IDENTITY_WITHIN2PIXELS' if expected_error<=2 else 'FAIL_IDENTITY_PREDICTION'))
"""
s=s.replace(needle,extra+needle);s=s.replace("status='pass',N1=summary['N1']","status='pass',N4=identity['N4'],N1=summary['N1']");create('verify_E455_whole_processed_frame.py',s)
s=Path('tools/freeze_E442_outputs.py').read_text(encoding='utf8').replace('E442','E455');create('freeze_E455_outputs.py',s)
print('E455 entrypoints derived; original results unchanged')
