from pathlib import Path
import sys,hashlib,json,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import check_guard,seal
check_guard('LR083_EXACT_CATALOGUE_DELIVERY');root=Path('data/raw/external_herbals/LR083_catalogues');receipts=load(root/'acquisition.json');assert len(receipts)==2
for r in receipts:
    data=Path(r['path']).read_bytes();assert r['status']==200 and r['complete'] and r['requested_url']==r['resolved_url'];assert len(data)==r['bytes']==int(r['headers']['Content-Length']) and hashlib.sha256(data).hexdigest()==r['sha256'];assert data.rstrip().endswith(b'</html>')
index=(root/'collection/body.bin').read_text(encoding='utf8');item=(root/'ljs46/body.bin').read_text(encoding='utf8');assert 'href="/Data/0001/html/ljs62.html"' in index and 'href="/Data/0001/ljs62/data/ljs62_TEI.xml"' in index;assert 'href="/Data/0001/ljs46/data/master/0266_0008.tif"' in item and 'Plant names in Latin' in item
web=list(Path('results/LR083/v1/WEB').glob('*.json'));assert len(web)==2
dump(Path('results/LR083/v1/operation_ledger.json'),dict(queries=2,web_opens=2,web_timeouts=2,finds=0,direct_http_requests=2,successful_complete_html_bodies=2,total_raw_bytes=sum(r['bytes'] for r in receipts),redirects_observed=0,images_downloaded=0,images_viewed=0,unspent_web_budget_closed=True,raw_metadata_amendment_preserved=True))
dump(Path('results/LR083/retention_validation.json'),dict(all_complete=True,catalogue_delivery_ready=True,particular_plant_label_pair_ready=False,new_candidate='LJS62 source-linked catalogue/XML only',no_image_or_native_use=True,raw_hashes_verified=True))
paths=[p.as_posix() for p in root.rglob('*') if p.is_file()]+['literature/notes/LR083_open_labeled_herbal_control_scope.md','literature/notes/LR083_raw_metadata_amendment.md']
b={p:sha(p) for p in paths+['tools/acquire_LR083_catalogue_metadata.py']}
note='LR083Penn openherbal metadata delivery succeeds after2webtimeouts:2HTTP200HTML bodies388675bytes preserved. LJS46Latinplantnames/image routes, no exactplantlabeltruth or pixels; source-index LJS62catalogue/XML lead next. No native exposure.'
print(seal('LR083','reports/LR083_OPEN_HERBAL_CATALOGUE_REPORT.md',note,paths,'Institutional botanical control metadata and raw delivery, no image or semantic admission',b))
