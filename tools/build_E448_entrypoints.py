from pathlib import Path
def create(name,text):
    p=Path('tools')/name;assert not p.exists();p.write_text(text,encoding='utf8')
s=Path('tools/run_E446_partial_registration.py').read_text(encoding='utf8').replace('E446','E448')
s=s.replace('from tools.E448_partial_frames import cases,invert_reference','from tools.E448_processed_frames import cases\nfrom src.imaging.documented_uv_style import plate,jpeg85')
s=s.replace("'tests.test_E448_partial_frames'","'tests.test_documented_uv_style'").replace('Ran 13 tests','Ran 14 tests').replace('PASS_13_FIXTURES','PASS_14_FIXTURES')
s=s.replace('for name,raw_source,target,true,positive in cases():\n    source=invert_reference(raw_source)','for name,source,raw_target,true,positive in cases():\n    target,target_jpeg=jpeg85(plate(raw_target))')
s=s.replace("Image.fromarray(raw_source).save(r/'raw_reference.png');", "Image.fromarray(raw_target).save(r/'raw_target.png');(r/'processed_target.jpg').write_bytes(target_jpeg);")
create('run_E448_processed_registration.py',s)
s=Path('tools/verify_E446_partial_registration.py').read_text(encoding='utf8').replace('E446','E448').replace('Ran 13 tests','Ran 14 tests').replace('E448_PARTIAL_REGISTRATION','E448_PROCESSED_REGISTRATION')
s=s.replace('import sys,math,hashlib','import sys,math,hashlib,subprocess')
old="with Image.open(r/'raw_reference.png') as im:raw=np.asarray(im).copy()\n    assert np.array_equal(source,255-raw)"
assert old in s
new="""with Image.open(r/'raw_target.png') as im:raw=np.asarray(im).copy()
    independent_input=r/'audit_raw_RGB.png';Image.fromarray(raw).convert('RGB').save(independent_input)
    independent_jpeg=r/'audit_original_recipe.jpg'
    sub=subprocess.run([sys.executable,'data/raw/E433_annotation_docs/scripts/gen_uv_plate.py',str(independent_input),str(independent_jpeg)],capture_output=True,text=True)
    assert sub.returncode==0,sub.stderr
    assert independent_jpeg.read_bytes()==(r/'processed_target.jpg').read_bytes()
    with Image.open(independent_jpeg) as im:assert np.array_equal(np.asarray(im.convert('L')),target)"""
s=s.replace(old,new)
create('verify_E448_processed_registration.py',s)
s=Path('tools/freeze_E446_outputs.py').read_text(encoding='utf8').replace('E446','E448');create('freeze_E448_outputs.py',s)
print('E448 entrypoints derived; old experiments preserved')
