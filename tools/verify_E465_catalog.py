from pathlib import Path
from html.parser import HTMLParser
import sys,hashlib,urllib.parse
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E465_preregistration.json');f=load('data/metadata/E465_acquired_catalog_binding_v1.json');verify_bindings(p['bindings']);verify_bindings(f['bindings']);o=Path('results/E465/v1');assert not (o/'independent_catalog_audit.json').exists();r=load(o/'receipt.json');s=load(o/'summary.json');g=load('logs/storage_resume_2026_10_03/E465_SCHOENBERG_ACQUISITION_guard.json');assert not g['storage_events'] and not g['stop_reason'];assert r['url']==p['url'] and s['requests']==1 and r['redirects']<=2;success=r['status']=='pass_available_catalog';path=Path(r['raw_path']) if success else Path(r['partial_path']);data=path.read_bytes() if path.exists() else b'';assert len(data)==r['received_bytes']==s['received_bytes'];digest=hashlib.sha256(data).hexdigest();assert digest==(r['sha256'] if success else r['partial_sha256']) if data or path.exists() else r['partial_sha256'] is None;assert len(data)<=p['maximum_bytes']+4096
if success:
    assert g['worker_returncode']==0 and r['HTTP_status']==200 and r['headers'].get('Content-Type',r['headers'].get('content-type','')).split(';')[0].lower()=='text/html';text=data.decode('utf8');assert 'Schoenberg' in text
    class Links(HTMLParser):
        def __init__(self):super().__init__();self.links=[]
        def handle_starttag(self,tag,attrs):
            if tag=='a':
                for k,v in attrs:
                    if k=='href' and v and '/Data/' in v:self.links.append(v)
    parser=Links();parser.feed(text);assert len(parser.links)==r['item_link_count']==load(o/'structural_summary.json')['catalog_item_link_count']>0
else:assert g['worker_returncode']!=0 and 'error' in r
assert 'Ran 4 tests' in (o/'fixtures.stderr.txt').read_text(encoding='utf8');verify_bindings(f['bindings']);dump(o/'independent_catalog_audit.json',dict(status='pass_preservation_and_scope',catalog_available=success,requests=1,bytes=len(data),independent_sha256=digest if path.exists() else None,catalog_item_links=r.get('item_link_count'),raw_metadata_no_images_or_script_execution=True,not_period_script_comparator_selected=True));print(load(o/'independent_catalog_audit.json'))
