from pathlib import Path
def create(name,text):
    p=Path('tools')/name;assert not p.exists();p.write_text(text,encoding='utf8')
s=Path('tools/run_E447_reference_registration.py').read_text(encoding='utf8').replace('E447','E449')
s=s.replace('from tools.E449_reference_frames import preprocess','from tools.E449_processed_reference_frames import preprocess').replace("'tests.test_E449_reference_frames'","'tests.test_E449_processed_reference_frames','tests.test_documented_uv_style'").replace('Ran 13 tests','Ran 19 tests').replace('PASS_13_FIXTURES','PASS_19_FIXTURES').replace('inverted=key', 'reference=key').replace('source_only_inversion=key', 'reference_unmodified_and_target_recipe=key')
create('run_E449_processed_reference_registration.py',s)
s=Path('tools/verify_E447_reference_registration.py').read_text(encoding='utf8').replace('E447','E449').replace('Ran 13 tests','Ran 19 tests').replace('E449_REFERENCE_REGISTRATION','E449_PROCESSED_REFERENCE_REGISTRATION')
s=s.replace('import sys,math,hashlib','import sys,math,hashlib,subprocess')
old="gray=region.convert('L');gray=Image.fromarray(255-np.asarray(gray)) if key=='source' else gray;expected="
assert old in s
new="""gray=region.convert('L')
        if key=='target':
            audit_input=o/'audit_target_region_RGB.png';region.save(audit_input)
            audit_output=o/'audit_original_recipe_target.jpg'
            sub=subprocess.run([sys.executable,'data/raw/E433_annotation_docs/scripts/gen_uv_plate.py',str(audit_input),str(audit_output)],capture_output=True,text=True)
            assert sub.returncode==0,sub.stderr
            with Image.open(audit_output) as recipe_image:gray=recipe_image.convert('L').copy()
        expected="""
s=s.replace(old,new);create('verify_E449_processed_reference_registration.py',s)
s=Path('tools/freeze_E447_outputs.py').read_text(encoding='utf8').replace('E447','E449');create('freeze_E449_outputs.py',s)
print('E449 entrypoints derived; failed E447 unchanged')
