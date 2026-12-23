from pathlib import Path
import sys,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.E189_pixel_runtime_helpers import configure
import numpy as np,torch
from tools.E191_pixel_FIT_helpers import historical_rows,tensor_inputs
from tools.run_positional_inventory import load,dump,sha
from tools.E186_synthetic_reference import scalar_features
rows,meta,groups,donors=historical_rows();old=np.load('results/E172/v1/features.npz',allow_pickle=False);checks=0;maxdiff=0.;out=[]
for key,row in rows.items():
 np.testing.assert_array_equal(row['views']['original']['X'],old[row['feature_keys']['coarse']])
 for geometry,view in row['views'].items():
  ref=scalar_features(view['reading'][:,::-1].copy());d=float(np.max(np.abs(ref-view['X'])));assert d<=5e-15;maxdiff=max(maxdiff,d);np.testing.assert_array_equal(ref.astype(np.float32),view['X'].astype(np.float32));assert view['X'].flags.c_contiguous and view['reading'].flags.c_contiguous;T=len(view['X']);assert T>=row['minimum_frames_both'];checks+=1;out.append(dict(key=key,geometry=geometry,frames=T,reading_sha256=hashlib.sha256(view['reading'].tobytes()).hexdigest(),features_SHA256=hashlib.sha256(view['X'].tobytes()).hexdigest()))
old.close();dump(Path('logs/research_continuation_to_5pct/E191_FIT_view_preflight_v1.json'),dict(status='pass',raw_existing_FIT_only=True,rows=len(rows),views=checks,original_feature_arrays_bit_equal=176,all_canonical_C_arrays=True,all_independent_scalar_F32_values_exact=True,maximum_scalar_difference=maxdiff,all_geometry_targets_feasible=True,model_updates_or_predictions=False,CAL_FINAL_native_unselected_author_test_exposed=False,view_hashes=out,script_sha256=sha(__file__)));print(dict(rows=len(rows),views=checks,maxdiff=maxdiff))
