from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.corpus.source_pair_identity import catalogue_rows,image_recipe
from src.corpus.manuscript_inventory import inventory
O=Path('results/E158/v1');r=load('data/metadata/E158_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
raw=Path('data/raw/E083_sources/biblia_catalogue.txt').read_bytes();cat=catalogue_rows(raw);inv=load('results/E083/v1/biblia_inventory.json');identities=load('results/E151/v1/source_identities.json');exposed={(z['catalogue_row']['fields']['library'],z['catalogue_row']['fields']['Shelfmark']) for z in identities};result=inventory(cat['rows'],inv['entries'],exposed);dump(O/'catalogue_parse.json',cat);dump(O/'associations.json',result['records']);dump(O/'documentary_groups.json',result['groups']);dump(O/'all_candidates.json',result['candidates']);recipes=[]
for z in result['roster']:
 rec=dict(z)
 try:rec['image_recipe']=image_recipe(z['JPEG_entry'],inv['total_bytes']);rec['image_recipe_ready']=True
 except ValueError as e:rec['image_recipe_ready']=False;rec['image_recipe_error']=str(e)
 rec['annotation_range_planning']=dict(entry=z['XML_entry'],archive_total_bytes=inv['total_bytes'],same_checked_header_body_CRC_policy_required=True,no_request_made=True);recipes.append(rec)
dump(O/'planning_roster.json',recipes);summary=dict(result['summary'],exposed_documentary_groups=[list(k) for k in sorted(exposed)],selected_image_recipe_ready=sum(z['image_recipe_ready'] for z in recipes),selected_candidate_images_total_bytes=sum(z['JPEG_entry']['bytes'] for z in recipes),selected_candidate_XML_total_bytes=sum(z['XML_entry']['bytes'] for z in recipes),future_role_assignment_frozen=False,independent_scribe_or_rights_certified=False);dump(O/'summary.json',summary);dump(O/'execution.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),metadata_only=True,new_source_downloads=0,new_CONTENT_read=False,new_pixels_read=False,native_data_read=False,model_fitted=False));print(summary)
