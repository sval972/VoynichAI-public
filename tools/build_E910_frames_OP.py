from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,local,now
assert local('data/metadata/E910_preregistration.json').exists()
f=read('data/metadata/E909_code_freeze.json');rows=[]
names=['E909_io.py','E909_contract.py','E909_reference.py','E909_png_worker.py','E909_verify.py',
 'E909_reading.py','run_E909.py','record_E909_observation.py','issue_E909_launch_permit.py']
edits=[('E909','E910'),('list(range(1,9))','list(range(9,25))'),('[1,2,3,4,5,6,7,8]','list(range(9,25))'),
 ('range(1,9)','range(9,25)'),("'-f','1','-l','8'","'-f','9','-l','24'"),
 ('len(rows)==8','len(rows)==16'),("'PLANT_LABEL','OTHER'","'PLANT_LABEL','CONTENTS_LOCATOR','SECTION_HEADING','OTHER'")]
for n in names:
 old='tools/'+n;assert sha(old)==f['bindings'][old],old
 s=local(old).read_text(encoding='utf8')
 for a,b in edits:s=s.replace(a,b)
 if n in ['E909_contract.py','E909_reference.py']:
  s=s.replace('def observation(v,page):','def base_observation(v,page):').replace('def inventory(rows):','def unused_bibliographic_inventory(rows):')
  if n=='E909_contract.py':
   s+='\nfrom tools import E910_pairs as links\ndef observation(v,page):\n base_observation({k:v[k] for k in links.BASE},page)\n return links.extension(v)\ndef inventory(rows):\n return links.inventory(rows)\n'
  else:
   s+='\nfrom tools import E910_pair_reference as links\ndef observation(v,page):\n keys={"PDF_page","view_status","printed_page_labels","content_types","visible_literals","plate_or_plant_image_visible","plant_label_visible","observations","inferences","unknowns"}\n try:return base_observation({k:v[k] for k in keys},page) and links.extension(v)\n except (KeyError,TypeError,ValueError):return False\ndef inventory(rows):\n return links.inventory(rows)\n'
 target='tools/'+n.replace('E909','E910');ast.parse(s)
 with local(target).open('xb')as out:out.write(s.encode('utf8'))
 rows.append(dict(source=old,source_SHA256=sha(old),target=target,initial_adapter_SHA256=sha(target)))
write('data/metadata/E910_frame_derivation.json',dict(utc=now(),origin='data/metadata/E909_code_freeze.json',
 origin_SHA256=sha('data/metadata/E909_code_freeze.json'),files=rows,
 transformations=[dict(before=a,after=b)for a,b in edits],separate_pair_locator_implementations=True,
 new_independent_bound_view_gate_qualified_before_source=True,old_sources_code_results_views_unchanged=True,
 final_release_binds_prospective_revisions=True,no_source_render_view=True))
print('E910 frame adapters and extended independent evidence interpreters instantiated; no source render/view.')
