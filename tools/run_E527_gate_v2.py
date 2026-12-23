from pathlib import Path
from collections import Counter
import sys,time,subprocess,tarfile
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.copy_text_projection_v2 import project_copy
from src.corpus.annotation_folio_gate import classify
p=load('data/metadata/E527_preregistration_v2.json');verify_bindings(p['bindings']);o=Path('results/E527/v2');o.mkdir(parents=True,exist_ok=False);start=time.monotonic();q=subprocess.run([sys.executable,'-m','unittest','tests.test_copy_projection_and_gate_v2'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 17 tests' in q.stderr
member=load('results/E526/v1/schema_prefix_metadata.json')['selected_member']
with tarfile.open('data/raw/E526_annotation_package/project.tar.gz','r:gz') as archive:
 f=archive.extractfile(member);assert f is not None
 with f:projected=project_copy(f,'digipal_image',p['projected_columns'])
dump(o/'image_identity_metadata_projection.json',projected);rows=[];ids=[];split=load('data/metadata/folio_split.json')
for row in projected['rows']:
 meta=row['fields'];ids.append(meta['id']);rows.append(dict(source_line_ordinal=row['source_line_ordinal'],gate=classify(meta,split)))
assert len(ids)==len(set(ids));dump(o/'all_image_metadata_dispositions.json',rows);summary=dict(status='pass_execution_metadata_only',projected_image_records=len(rows),dispositions=dict(Counter(r['gate']['status'] for r in rows)),reasons=dict(Counter(r['gate']['reason'] for r in rows)),body_seconds=time.monotonic()-start,native_geometry_transcription_or_pixels_decoded=0,not_frame_or_label_truth=True);assert summary['body_seconds']<120;dump(o/'summary.json',summary);print(summary,flush=True)
