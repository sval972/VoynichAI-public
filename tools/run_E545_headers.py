from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.bounded_tar_headers import scan_headers
from src.imaging.raster_metadata_gate_v2 import select_member
p=load('data/metadata/E545_preregistration.json');verify_bindings(p['bindings']);source=load('data/metadata/E545_verified_source_binding.json');verify_bindings(source['bindings']);assert sha(source['archive_path'])==source['archive_sha256'];assert load('data/metadata/folio_split.json')['f1']['split']=='train';out=Path('results/E545/v1');out.mkdir(parents=True,exist_ok=False);inventory=scan_headers(source['archive_path'],p['max_members'],p['max_total_bytes'],p['max_member_bytes'],p['seconds']);dump(out/'header_inventory.json',inventory)
selection=select_member(inventory['headers'],p['target']['image_metadata']['iipimage'],p['max_member_bytes']) if inventory['status']=='COMPLETE_SAFE_HEADER_INVENTORY' else dict(status='REFUSED_INCOMPLETE_HEADER_INVENTORY')
dump(out/'target_route_readiness.json',dict(target=p['target'],selection=selection,P1_exact_one_route=(selection['status']=='EXACT_DECLARED_ROUTE_CANDIDATE'),no_native_pixel_or_label_decode=True))
