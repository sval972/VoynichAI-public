from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E892_io as io
from tools.lookup_source_history import drive
a=io.read('results/E856/v1/independent_audit.json');assert a['canonical_design_sha256']=='1c2bb3d672faf6b5378998b7b090c26eb1dfcc28af1f7020741efd6613b180b2';rows=[]
for item in a['design']['items']:
 s=dict(label='plate_'+str(item['plate']),path=item['image_path'],**io.identity(io.local(item['image_path']),20*2**20));assert s['SHA256']==item['image_sha256'];s.update(PDF_page=item['image_PDF_page']);rows.append(s);drive('data/metadata/OP006_source_history_index.json',dict(url=None,sha256=s['SHA256'],PDF_pages=[s['PDF_page']]),'data/metadata/E893_'+s['label']+'_source_history.json')
for label,spec in [('font',io.read('data/metadata/E892_preregistration.json')['font_source']),('weight',io.read('data/metadata/E888_preregistration.json')['weight_source'])]:drive('data/metadata/OP006_source_history_index.json',dict(url=None,sha256=spec['SHA256'],PDF_pages=None),'data/metadata/E893_'+label+'_source_history.json')
io.write('data/metadata/E893_source_identities.json',dict(utc=io.now(),images=rows,preparation_stat_streamhash_only_no_pixel_decode_or_view=True,canonical_design_sha256=a['canonical_design_sha256']));print('E893 exact existing-source histories prepared; no source decode or inference')
