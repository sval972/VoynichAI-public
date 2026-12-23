"""Register new finite ordinary-paragraph physical-wrap scope after history."""
import json,hashlib
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1]
ps=['experiments/20261031_CYCLE10_PHYSICAL_WRAP_DECISION.md','experiments/E1146_PHYSICAL_WRAP_FEASIBILITY_PROTOCOL.md','tools/prepare_E1146.py','data/metadata/E1146_f103r_source_history.json','data/metadata/E1146_f105r_source_history.json','data/metadata/yale_canvases.json','data/metadata/folio_split.json','reports/LR106_CORRIDOR_PRIOR_ART_REPORT.md','reports/E740_CORRIDOR_STATIC_METHODS_REPORT.md','reports/E741_TRAIN_GRAPHIC_GAP_SUPPORT_REPORT.md','reports/E1130_F78R_PHYSICAL_REPORT.md','reports/E1145_WORD_WRAP_POSITION_REPORT.md','results/E1145/manifest.json']
split=json.loads((R/'data/metadata/folio_split.json').read_text());assert split['f103']['split']=='train' and 'f103r' in split['f103']['pages']
with (R/'data/metadata/E1146_preregistration.json').open('x',encoding='utf-8') as f:json.dump(dict(utc=datetime.now(timezone.utc).isoformat(),before_retrieval_or_pixels=True,source_page='f103r',source_group='f103',split='TRAIN',url='https://collections.library.yale.edu/iiif/2/1006254/full/full/0/default.jpg',expected_dimensions=[2688,3805],request_attempt_cap=2,request_seconds=30,entity_cap=8388608,derived_cap=33554432,navigation_views=1,original_pixel_windows=10,paragraph='topmost eligible,first5physicalrows',gap_fraction=.05,spare_fraction=.01,min_uncertainty_pixels=6,required_clear_fits=2,source_SHA_unknown=True,f105r_acquisition_authorized=False,protected_reads_authorized=False,bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in ps}),f,indent=2);f.write('\n')
print('E1146 registered before retrieval/pixels; f103rTRAINonly, onefinitepanel')
