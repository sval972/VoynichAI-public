"""Additive adapters from qualified E846 control; originals never modified."""
from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parents[1];sources={};outputs={}
def save(name,text):
 p=R/'tools'/name
 with p.open('xb') as f:f.write(text.encode('utf8'))
 outputs[p.relative_to(R).as_posix()]=hashlib.sha256(p.read_bytes()).hexdigest()
def original(name):
 p=R/'tools'/name;b=p.read_bytes();sources[p.relative_to(R).as_posix()]=hashlib.sha256(b).hexdigest();return b.decode('utf8').replace('E846','E847')
text=original('E846_geometry_worker.py').replace('len(pdf.pages)!=37','len(pdf.pages)!=21').replace('page_count=37','page_count=21');save('E847_geometry_worker.py',text)
text=original('run_E846.py').replace('import pdfinfo','import pdfinfo,agrees').replace("'-f','31','-l','32'","'-f','9','-l','14'").replace('180','240').replace('min(90,left)','min(120,left)').replace('equal=prod==ref','equal=agrees(prod,ref)');save('run_E847.py',text)
text=original('E846_png_worker.py').replace("f\"/page-{p['PDF_page']}.png\"","f\"/page-{p['PDF_page']:02}.png\"").replace("[f'page-{i}.png' for i in [31,32]]","[f'page-{i:02}.png' for i in range(9,15)]");save('E847_png_worker.py',text)
text=original('E846_verify.py').split('\ndef decision(')[0].replace('import pdfinfo','import pdfinfo,agrees').replace("'-f','31','-l','32'","'-f','9','-l','14'").replace('],90)','],120)').replace('<=180','<=240').replace('==[31,32]','==list(range(9,15))')
old="g['producer']==io.read(out+'/producer_geometry.json')==g['reference']==pdfinfo(io.read(out+'/pdfinfo_supervisor.json')['stdout'],reg['fixed_PDF_pages'])"
new="g['producer']==io.read(out+'/producer_geometry.json') and g['reference']==pdfinfo(io.read(out+'/pdfinfo_supervisor.json')['stdout'],reg['fixed_PDF_pages']) and agrees(g['producer'],g['reference'])"
assert old in text;text=text.replace(old,new);save('E847_verify.py',text)
text=original('next_E846_view.py').replace('from tools.E847_view_contract import choose','from tools.E846_view_contract import choose');save('next_E847_view.py',text)
text=original('record_E846_observation.py').replace('page in [31,32]','page in list(range(9,15))').replace("observation(out,i,reg['record_keys'])","observation(out,i)");save('record_E847_observation.py',text)
save('E847_preflight.py',original('E846_preflight.py'))
for n in range(9,15):save(f'record_E847_page{n:02}.py',f"import sys,runpy\nsys.argv=['tools/record_E847_observation.py','data/metadata/E847_page{n:02}_input.json'];runpy.run_path('tools/record_E847_observation.py',run_name='__main__')\n")
with (R/'data/metadata/E847_adapter_build_manifest.json').open('x',encoding='utf8') as f:json.dump(dict(original_code_bindings=sources,generated_code_bindings=outputs,originals_unchanged=True,source_free=True),f,indent=2);f.write('\n')
