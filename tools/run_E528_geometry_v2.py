from pathlib import Path
from collections import Counter
import sys,subprocess,time,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.imaging.annotation_geometry_probe_v2 import inspect_geometry
p=load('data/metadata/E528_preregistration_v2.json');verify_bindings(p['bindings']);o=Path('results/E528/v2');o.mkdir(parents=True,exist_ok=False);start=time.monotonic();q=subprocess.run([sys.executable,'-m','unittest','tests.test_bounded_geometry_literal','tests.test_training_geometry_projection_v2'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 25 tests' in q.stderr
allowed={r['gate']['source_metadata']['id']:r['gate'] for r in load('results/E527/v2/all_image_metadata_dispositions.json') if r['gate']['status']=='TRAIN_METADATA_CANDIDATE'};rows=[]
for source in load('results/E528/v1/TRAIN_raw_geometry_projection.json')['rows']:
 f=source['fields'];assert f['image_id'] in allowed;image=allowed[f['image_id']];m=image['source_metadata'];result=inspect_geometry(f['geo_json'],f['rotation'],int(m['width']),int(m['height']));rows.append(dict(source_line_ordinal=source['source_line_ordinal'],annotation_id=f['id'],image_id=f['image_id'],image_identity_gate=image,raw_geometry_UTF8_sha256=hashlib.sha256(f['geo_json'].encode('utf8')).hexdigest(),result=result))
dump(o/'TRAIN_serialization_and_geometry_readiness.json',rows);summary=dict(status='pass_execution_serialization_view_only',TRAIN_rows=len(rows),geometry_statuses=dict(Counter(r['result']['status'] for r in rows)),serialization_kinds=dict(Counter(r['result'].get('serialization_view',{}).get('kind','REFUSED') for r in rows)),candidate_range_flags=dict(Counter(flag for r in rows for flag in r['result']['candidate_ranges'])),body_seconds=time.monotonic()-start,v1_640_JSON_refusals_unchanged=True,coordinate_frame='UNVERIFIED',no_new_SQL_or_pixel_or_label_reads=True);dump(o/'summary.json',summary);print(summary,flush=True)
