from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
reg=load('data/metadata/E362_preregistration.json');obs=load('data/metadata/E362_physical_observations_v1.json');region=obs['regions'][0];anchors=region['supplied_codepoint_anchors'];x0,y0,x1,y1=region['raw_box']
assert ''.join(a['supplied_code'] for a in anchors)==reg['selected_pair']['ZL_literal'].replace('.','')==reg['selected_pair']['IT_literal'].replace('.','')
assert len(anchors)==9 and all(x0<=a['raw_anchor'][0]<x1 and y0<=a['raw_anchor'][1]<y1 and a['approximate_not_atomic_bbox'] for a in anchors)
box=region['supported_target_raw_box'];assert x0<=box[0]<box[2]<=x1 and y0<=box[1]<box[3]<=y1
assert all(box[0]<=a['raw_anchor'][0]<box[2] and box[1]<=a['raw_anchor'][1]<box[3] for a in anchors)
dump(Path('results/E362/coordinate_annotation_validation.json'),dict(status='pass',supplied_codepoints=9,all_approximate_anchors_bounded_in_source_region=True,original_witness_literals_unchanged=True,observation_sha256=sha('data/metadata/E362_physical_observations_v1.json'),no_independent_visual_certification=True))
print('E362 coordinate bounds and witness-codepoint order pass')
