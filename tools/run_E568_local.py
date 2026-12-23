from pathlib import Path
from datetime import datetime,timezone
import sys,unittest
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.imaging.reference_frame_reexpression import reexpress
from src.imaging.local_frame_support import local_support,compose_inverse
from src.imaging.mapped_context_view import enclosing_box
p=load('data/metadata/E568_local_binding.json');verify_bindings(p['bindings']);suite=unittest.defaultTestLoader.loadTestsFromNames(['tests.test_reference_frame_reexpression','tests.test_local_frame_support']);test=unittest.TextTestRunner(verbosity=2).run(suite);assert test.wasSuccessful() and test.testsRun==12;g=load('data/metadata/E568_geometry_binding.json');B=load('results/E564/v1/original_frame_candidate.json')['original_source_to_target_affine_matrix'];C=load('results/E566/local_geometric_support.json')['annotation_to_optical_candidate_matrix'];old=load('data/metadata/E567_preregistration.json');rows=[]
for spec,state in zip(g['sources'],load('results/E568/geometry/summary.json')['rows']):
    if not state['candidate_geometry_accepted']:rows.append(dict(identity=spec['identity'],status='NOT_EVALUATED_GLOBAL_MAP_REFUSED',local_pass=False,no_crop_or_view=True));continue
    frames=load(spec['root']+'/working_frames.json');F=load(spec['root']+'/original_frame_candidate.json')['original_source_to_target_affine_matrix']
    with np.load(spec['root']+'/fitted_candidate.npz',allow_pickle=False) as data:b={k:data[k].copy() for k in data.files}
    J,observed=reexpress(F,B,b['matched_target'],frames[1]['original_size'],frames[1]['working_size']);support=local_support(b['matched_source'],observed,b['check_indices'],J,frames[0]['original_size'],frames[0]['working_size'],p['primary_dimensions'],p['primary_dimensions'],p['fixed_primary_center'],p['radius_primary_pixels']);passed=support['status']=='PASS_LOCAL_CONTEXT_LOCATION_SUPPORT';chain=compose_inverse(F,C);row=dict(identity=spec['identity'],status='LOCAL_SUPPORT_EVALUATED',local_pass=passed,support=support,new_to_primary_matrix=J.tolist(),annotation_to_new_candidate_matrix=chain.tolist(),mapped_boxes=None,no_crop_or_view=True)
    if passed:row['mapped_boxes']={kind:enclosing_box(old['source_'+kind+'_box'],chain,*frames[0]['original_size']) for kind in ['core','context']}
    rows.append(row)
target=Path('results/E568/local_support.json');freeze=Path('data/metadata/E568_local_output_freeze.json');assert not target.exists() and not freeze.exists();dump(target,dict(P4=all(r['local_pass'] for r in rows),rows=rows,manual_views=0,old_failed_targets_unchanged=True));dump(freeze,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_local_audit_or_optical_crop_preparation=True,bindings={target.as_posix():sha(target)}));print(dict(P4=all(r['local_pass'] for r in rows),rows=[dict(identity=r['identity'],local_pass=r['local_pass'],support={k:r['support'][k] for k in ['check_pairs','quadrants','p95_primary_pixels','max_primary_pixels']} if 'support' in r else None) for r in rows]))
