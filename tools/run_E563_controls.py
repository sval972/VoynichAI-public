from pathlib import Path
from datetime import datetime,timezone
import sys,time,unittest,hashlib
sys.path.insert(0,str(Path.cwd()))
import numpy as np,cv2
from PIL import Image,TiffImagePlugin
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E563_control_cases import control_cases
from src.imaging.single_strip_u16 import decode,working
from src.imaging.affine_frame_registration import prepare_pair,evaluate,apply
p=load('data/metadata/E563_preregistration.json');verify_bindings(p['bindings']);runtime=load('data/metadata/E563_runtime.json');assert cv2.__version__==runtime['cv2_version']
for r in runtime['native_extensions']:assert sha(r['path'])==r['sha256']
suite=unittest.defaultTestLoader.discover('tests',pattern='test_single_strip_u16.py');test=unittest.TextTestRunner(verbosity=2).run(suite);assert test.wasSuccessful() and test.testsRun==12;o=Path('results/E563/v1');o.mkdir(parents=True,exist_ok=False);rows=[];start=time.monotonic();probes=np.asarray([(x,y) for y in [0,255.5,511] for x in [0,255.5,511]],dtype=float)
for name,world,target,truth,positive in control_cases():
    r=o/name;r.mkdir();raw=(world.astype(np.uint16)*211+1234).astype('>u2' if name=='positive_affine2' else '<u2');path=r/'raw_u16.tif';info=TiffImagePlugin.ImageFileDirectory_v2();info[274]=1;info[277]=1;Image.fromarray(raw).save(path,compression='raw',tiffinfo=info);rgb=np.repeat(target[:,:,None],3,axis=2);targetpath=r/'target_RGB.png';Image.fromarray(rgb).save(targetpath);pixels,meta=decode(path);assert np.array_equal(pixels,raw);row=dict(case=name,positive=positive,known_matrix=None if truth is None else truth.tolist(),source_path=path.as_posix(),source_sha256=sha(path),target_path=targetpath.as_posix(),target_sha256=sha(targetpath),source_decode_metadata=meta)
    try:source,tone=working(pixels)
    except ValueError as error:
        assert name=='negative_blank' and str(error)=='Fixed contrast interval is flat; no fallback';row.update(status='REFUSED_FIXED_CONTRAST_FLAT',registered_prediction_met=not positive,true_probe_max_error_pixels=None);dump(r/'metrics.json',row);rows.append(row);continue
    sourcepath=r/'source_working.png';Image.fromarray(source).save(sourcepath);row.update(working_source_path=sourcepath.as_posix(),working_source_sha256=sha(sourcepath),tone=tone);bundle=prepare_pair(source,target);candidate=r/'fitted_candidate.npz';np.savez_compressed(candidate,**bundle);dump(r/'fit_before_checks.json',dict(frozen_utc=datetime.now(timezone.utc).isoformat(),candidate_path=candidate.as_posix(),sha256=sha(candidate),check_metrics_not_yet_evaluated=True,fit_uses_even_grid_cells_only=True));metrics,residual=evaluate(bundle);np.save(r/'all_pair_residuals.npy',residual);error=None
    if truth is not None and bundle['matrix'].shape==(2,3):error=float(np.max(np.sqrt(np.sum((apply(bundle['matrix'],probes)-apply(truth,probes))**2,axis=1))))
    met=metrics['status']=='ACCEPT_FIXED_AFFINE' and error is not None and error<=2 if positive else metrics['status']=='REFUSE_FIXED_AFFINE';row.update(**metrics,candidate_sha256=sha(candidate),true_probe_max_error_pixels=error,registered_prediction_met=met);dump(r/'metrics.json',row);rows.append(row);print(dict(case=name,status=row['status'],true_max=error,met=met),flush=True)
dump(o/'summary.json',dict(status='pass_execution',cases=6,P1='PASS_12_FIXTURES',P2=all(r['registered_prediction_met'] for r in rows if r['positive']),P3=all(r['registered_prediction_met'] for r in rows if not r['positive']),joint_registered_control_readiness=all(r['registered_prediction_met'] for r in rows),body_seconds=time.monotonic()-start,no_native_pixels=True))
