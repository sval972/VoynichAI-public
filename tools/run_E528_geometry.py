from pathlib import Path
from collections import Counter
import sys,tarfile,subprocess,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.train_copy_projection import project_training_copy
from src.imaging.annotation_geometry_probe import inspect_geometry
p=load('data/metadata/E528_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E528/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic();q=subprocess.run([sys.executable,'-m','unittest','tests.test_training_geometry_projection'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 15 tests' in q.stderr
meta=[r['gate'] for r in load('results/E527/v2/all_image_metadata_dispositions.json') if r['gate']['status']=='TRAIN_METADATA_CANDIDATE'];allowed={r['source_metadata']['id']:r for r in meta};assert len(allowed)==77;member=load('results/E526/v1/schema_prefix_metadata.json')['selected_member']
with tarfile.open('data/raw/E526_annotation_package/project.tar.gz','r:gz') as archive:
 f=archive.extractfile(member)
 with f:projection=project_training_copy(f,'digipal_annotation',p['columns'],'image_id',set(allowed))
dump(o/'TRAIN_raw_geometry_projection.json',projection);rows=[];ids=[]
for r in projection['rows']:
 fields=r['fields'];ids.append(fields['id']);image=allowed[fields['image_id']];m=image['source_metadata'];probe=inspect_geometry(fields['geo_json'],fields['rotation'],int(m['width']),int(m['height']));rows.append(dict(source_line_ordinal=r['source_line_ordinal'],annotation_id=fields['id'],image_id=fields['image_id'],graph_id_provenance_only=fields['graph_id'],image_identity_gate=image,result=probe))
assert len(ids)==len(set(ids));dump(o/'TRAIN_geometry_readiness.json',rows);summary=dict(status='pass_execution_TRAIN_geometry_only',permitted_image_IDs=77,admitted_TRAIN_annotation_rows=len(rows),TRAIN_images_with_annotations=len(set(r['image_id'] for r in rows)),geometry_statuses=dict(Counter(r['result']['status'] for r in rows)),refusal_reasons=dict(Counter(r['result']['reason'] for r in rows if r['result']['status']=='REFUSED_GEOMETRY')),candidate_range_flags=dict(Counter(v for r in rows for v in r['result']['candidate_ranges'])),body_seconds=time.monotonic()-start,coordinate_frame='UNVERIFIED',protected_geometry_and_all_pixels_not_decoded=True,no_graph_label_join=True);dump(o/'summary.json',summary);print(summary,flush=True)
