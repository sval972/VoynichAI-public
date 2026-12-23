from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import registration_commit
reg=load('data/metadata/LR038_scope_registration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
rec=load('literature/raw/LR038/metadata_request2.json');assert rec['status']==200 and sha(rec['path'])==rec['sha256']
doc=load(rec['path']);pages=list(doc['query']['pages'].values());assert len(pages)==1
file=pages[0];info=file['imageinfo'][0];assert len(file['imageinfo'])==1 and 'page260-' in info['thumburl']
idx=load('literature/raw/LR038/index_metadata_extraction.json');a=[x for x in idx['selected_anchors'] if x['text'].strip()=='254'];assert len(a)==1 and '.djvu/260' in a[0]['attributes']['href']
ext=info['extmetadata'];assert ext['LicenseShortName']['value']=='Public domain' and 'bibliothquedel58sociuoft' in ext['Credit']['value']
paths=['data/metadata/LR038_scope_registration.json',rec['path'],'literature/raw/LR038/metadata_request2.json','literature/raw/LR038/index_metadata_extraction.json','tools/freeze_LR038_alphabet_page.py']
out=Path('data/metadata/LR038_selected_article_page_freeze.json');assert not out.exists()
dump(out,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},selection='only original article printed254, uniquely mapped by source index to scan260',printed_page=254,scan_page=260,selected_url=info['thumburl'],source_file_title=file['title'],file_description_url=info['descriptionurl'],original_Djvu_sha1_metadata_not_locally_verified=info['sha1'],original_file_not_downloaded=True,provider_reported_thumb_geometry=[info['thumbwidth'],info['thumbheight']],URL_width_label_not_certified_pixel_width=True,rights_metadata=ext,selected_image_requests=1,optional_page253_not_selected=True,article_page_views_max=1,no_crop_rotation_enhancement=True,not_Perseee_unmasking=True))
registration_commit('LR038page',paths+[out.as_posix()],'Freeze independent original article page254 preview and source rights before pixels')
print(dict(frozen=out.as_posix(),printed_page=254,scan_page=260,selected_image_requests=1))
