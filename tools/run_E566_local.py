from pathlib import Path
from datetime import datetime,timezone
import sys,unittest
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.imaging.local_frame_support import local_support,compose_inverse
from src.imaging.affine_frame_registration import apply
p=load('data/metadata/E566_preregistration.json');verify_bindings(p['bindings']);suite=unittest.defaultTestLoader.discover('tests',pattern='test_local_frame_support.py');test=unittest.TextTestRunner(verbosity=2).run(suite);assert test.wasSuccessful() and test.testsRun==8;matrices=[np.array(load(m['root']+'/original_frame_candidate.json')['original_source_to_target_affine_matrix']) for m in p['maps']];chain=compose_inverse(matrices[1],matrices[0]);rows=[];centers=[]
for target in p['targets']:
    x0,y0,x1,y1=target['conditional_box'];center=[(x0+x1-1)/2,(y0+y1-1)/2];primary=apply(matrices[0],[center])[0];centers.append(dict(annotation_id=target['annotation_id'],conditional_annotation_box=target['conditional_box'],annotation_pixel_center=center,primary_center=primary.tolist(),candidate_optical_center=apply(chain,[center])[0].tolist(),H_minus_y_intent_and_ink_ownership_unresolved=True))
    for map_spec,matrix in zip(p['maps'],matrices):
        frames=load(map_spec['root']+'/working_frames.json')
        with np.load(map_spec['root']+'/fitted_candidate.npz',allow_pickle=False) as arrays:b={k:arrays[k].copy() for k in arrays.files}
        result=local_support(b['matched_source'],b['matched_target'],b['check_indices'],matrix,frames[0]['original_size'],frames[0]['working_size'],frames[1]['original_size'],frames[1]['working_size'],primary,p['radius_primary_original_pixels']);rows.append(dict(annotation_id=target['annotation_id'],map_identity=map_spec['identity'],**result))
out=Path('results/E566/local_geometric_support.json');freeze=Path('data/metadata/E566_output_freeze.json');assert not out.exists() and not freeze.exists();P1=all(r['status']=='PASS_LOCAL_CONTEXT_LOCATION_SUPPORT' for r in rows if r['map_identity']=='annotation_to_primary');P2=all(r['status']=='PASS_LOCAL_CONTEXT_LOCATION_SUPPORT' for r in rows if r['map_identity']=='optical_to_primary');dump(out,dict(P1=P1,P2=P2,rows=rows,centers=centers,annotation_to_optical_candidate_matrix=chain.tolist(),context_location_only_not_pixelwise_ink_registration=True,no_new_pixels_or_views=True));dump(freeze,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_local_geometry_audit=True,bindings={out.as_posix():sha(out)}));print(dict(P1=P1,P2=P2,rows=[{k:r[k] for k in ['annotation_id','map_identity','status','check_pairs','quadrants','p95_primary_pixels','max_primary_pixels']} for r in rows]))
