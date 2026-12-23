"""Check ownership before image decoding; only existing admitted PNGs are read."""
from pathlib import Path
from datetime import datetime,timezone
from PIL import Image
import numpy as np
import json,hashlib,sys
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from src.corpus.retained_point_probe import admit_metadata
def load(p):return json.loads((root/p).read_text())
reg=load('data/metadata/E758_preregistration.json')
for p,h in reg['bindings'].items():assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
assert load('results/E758/v1/gate_qualification.json')['success']
split=load('data/metadata/folio_split.json');mapping=load('results/E034/v1/mapping.json');regions=load('results/E034/v1/regions.json')
selected=admit_metadata(split,mapping,regions) # No image API before admission.
assert load('results/E034/v1/validation.json')['status']=='pass'
assert hashlib.sha256((root/'data/metadata/folio_split.json').read_bytes()).hexdigest()==mapping['hashes']['data/metadata/folio_split.json']
for p in selected.values():assert hashlib.sha256((root/p['path']).read_bytes()).hexdigest()==p['sha256']
context=np.asarray(Image.open(root/selected['P2_context']['path']))
detail=np.asarray(Image.open(root/selected['P2_detail']['path']))
assert list(context.shape[:2])==[230,1850] and list(detail.shape[:2])==[120,275]
assert np.array_equal(detail,context[55:175,1480:1755])
r=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',before_views=True,metadata_TRAIN_checked_before_image_decode=True,
       physical_group='f85_f86',page='f86v5',prior_case='E034/P2',locus='f86v5.27',
       exact_detail_channel_values=int(detail.size),detail_context_containment=True,original_JPEG_or_composite_decoded=False,
       image_paths=[selected[k]['path'] for k in ['P2_context','P2_detail']],native_textual_corpus_parsed=False,
       inherited_original_to_PNG_fidelity='E034 frozen validation plus fresh PNG/source-metadata hashes')
with (root/'results/E758/v1/source_admission.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(r))
