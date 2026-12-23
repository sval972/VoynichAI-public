from pathlib import Path
R=Path(__file__).resolve().parents[1]
text=(R/'tools/E1067_acquisition_check.py').read_text().replace('E1067','E1069')
text=text.replace("params=m.get_params()[1:];assert not params or len(params)==1 and params[0][0].lower()=='charset'and params[0][1].lower()in ['utf-8','utf8']","params=m.get_params()[1:];assert not params")
with(R/'tools/E1069_acquisition_check.py').open('x',encoding='utf8',newline='\n')as f:f.write(text)
text=(R/'tools/E1067_lifecycle.py').read_text().replace('E1067','E1069').replace('image_body_service_pointers_unselected=True','human_pixel_views=0').replace('complete_ledgers_identical=None','complete_common_contracts_identical=None').replace('projection=None','common=None')
text=text.replace("source_bytes=b['retained_bytes'],source_SHA256=b['sha256']","source_bytes=b['retained_bytes'],source_SHA256=b['sha256'],expected_dimensions=io.read(io.SPEC)['expected_dimensions']")
text=text.replace('transport/metadata/input','transport/two-decoder/input').replace('metadata GET','JPEG GET').replace('no parsing or images','no decode or human pixels').replace('complete metadata witnesses','two full-decode common contracts').replace('manifest metadata summary','technical decoder metadata summary')
with(R/'tools/E1069_lifecycle.py').open('x',encoding='utf8',newline='\n')as f:f.write(text)
for method,name in [('freeze','freeze'),('launch','launch'),('source','source'),('actual','final'),('prepare','prepare'),('record','record')]:
    code="from pathlib import Path\nimport sys\nsys.path.insert(0,str(Path(__file__).resolve().parents[1]))\nfrom tools.E1069_lifecycle import "+method+'\n'+method+'()\n'
    with(R/('tools/run_E1069_'+name+'_OP.py')).open('x',encoding='utf8',newline='\n')as f:f.write(code)
text=(R/'tools/qualify_E1067_context.py').read_text().replace('E1067','E1069')
with(R/'tools/qualify_E1069_context.py').open('x',encoding='utf8',newline='\n')as f:f.write(text)
print('E1069 full technical acquisition/decoder lifecycle created;0actual requests/decodes/views.')
