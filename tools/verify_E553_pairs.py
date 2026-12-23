from pathlib import Path
import sys,hashlib,math
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from PIL import Image
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E553_scalar_pair_audit import audit
verify_bindings(load('data/metadata/E553_pair_stage_binding.json')['bindings']);verify_bindings(load('data/metadata/E553_pair_output_binding.json')['bindings']);verify_bindings(load('data/metadata/E553_asset_output_binding.json')['bindings']);summary=load('results/E553/pairs/summary.json');wanted=['ZERO','MIRROR_X','MIRROR_Y','ROTATE_180','SHIFT_X_PLUS','SHIFT_X_MINUS','SHIFT_Y_PLUS','SHIFT_Y_MINUS'];checked=0;rows=[]
for row in summary['cases']:
    if row['status']!='COMPLETE_FIXED_PHOTOGRAPHIC_COMPUTATION':rows.append(dict(image_id=row['image_id'],status='REFUSAL_OR_ZERO_TARGET_PRESERVED',producer_status=row['status']));continue
    with Image.open(row['source_TIFF_path']) as image:image.seek(0);image.load();assert image.mode=='RGB';left=np.asarray(image).copy();left_hash=hashlib.sha256(image.tobytes()).hexdigest()
    with Image.open(row['primary_JPEG_path']) as image:image.load();assert image.mode=='RGB';right=np.asarray(image).copy();right_hash=hashlib.sha256(image.tobytes()).hexdigest()
    metrics=row['metrics'];assert [r['candidate'] for r in metrics['rows']]==wanted and metrics['stride']==metrics['offset']==8;checked+=audit(left,right,metrics);correlations=[r['correlation'] for r in metrics['rows']];margin=correlations[0]-max(correlations[1:]) if all(v is not None for v in correlations) else None
    if margin is None:assert metrics['zero_margin'] is None
    else:assert math.isclose(margin,metrics['zero_margin'],abs_tol=1e-12)
    assert left_hash==row['TIFF_decoded_SHA256'] and right_hash==row['primary_decoded_SHA256'] and row['P_exact']==metrics['exact_same_mode_and_pixels'] and row['P_limited']==metrics['limited_spatial_diagnostic'];rows.append(dict(image_id=row['image_id'],status='PASS_INDEPENDENT_FIXED_PAIR_ARITHMETIC',P_limited=row['P_limited'],P_exact=row['P_exact']))
requested=[r for r in summary['cases'] if r['status']!='SKIPPED_NO_TARGET'];assert summary['P4_all_requested_limited_photographic_matches']==(all(r['status']=='COMPLETE_FIXED_PHOTOGRAPHIC_COMPUTATION' and r['P_limited'] for r in requested) if requested else 'NOT_EVALUATED');dump(Path('results/E553/pairs/independent_pair_audit.json'),dict(status='pass',cases=rows,fixed_grid_candidate_points_checked=checked,exact_qualified_E547_scalar_audit_function_reused=True,no_production_comparison_import=True,shared_Pillow_image_codec_disclosed=True,new_manual_views=0))
