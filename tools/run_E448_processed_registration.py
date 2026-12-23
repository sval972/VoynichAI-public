from pathlib import Path
from datetime import datetime,timezone
import sys,time,subprocess,hashlib
sys.path.insert(0,str(Path.cwd()))
import numpy as np,cv2
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E448_processed_frames import cases
from src.imaging.documented_uv_style import plate,jpeg85
from src.imaging.affine_frame_registration import prepare_pair,evaluate,apply
p=load('data/metadata/E448_preregistration.json');verify_bindings(p['bindings']);env=load('data/metadata/E441_OpenCV_runtime_v1.json');assert cv2.__version__==env['version']=='4.13.0'
for r in env['native_extensions']:assert Path(r['path']).stat().st_size==r['bytes'] and hashlib.sha256(Path(r['path']).read_bytes()).hexdigest()==r['sha256']
o=Path('results/E448/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic();q=subprocess.run([sys.executable,'-m','unittest','tests.test_affine_frame_registration','tests.test_documented_uv_style'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 14 tests' in q.stderr;rows=[];probes=np.asarray([(x,y) for y in [0,255.5,511] for x in [0,255.5,511]],dtype=np.float64)
for name,source,raw_target,true,positive in cases():
    target,target_jpeg=jpeg85(plate(raw_target))
    assert time.monotonic()-start<300;r=o/name;r.mkdir();s=r/'source.png';t=r/'target.png';Image.fromarray(raw_target).save(r/'raw_target.png');(r/'processed_target.jpg').write_bytes(target_jpeg);Image.fromarray(source).save(s);Image.fromarray(target).save(t);bundle=prepare_pair(source,target);candidate=r/'fitted_candidate.npz';np.savez_compressed(candidate,**bundle);dump(r/'fit_before_checks.json',dict(frozen_utc=datetime.now(timezone.utc).isoformat(),candidate_path=candidate.as_posix(),sha256=sha(candidate),check_metrics_not_yet_evaluated=True,fit_uses_even_grid_cells_only=True));metrics,residual=evaluate(bundle);np.save(r/'all_pair_residuals.npy',residual);maxerr=None
    if true is not None and bundle['matrix'].shape==(2,3):maxerr=float(np.max(np.sqrt(np.sum((apply(bundle['matrix'],probes)-apply(true,probes))**2,axis=1))))
    expected=metrics['status']=='ACCEPT_FIXED_AFFINE' and maxerr is not None and maxerr<=2 if positive else metrics['status']=='REFUSE_FIXED_AFFINE';row=dict(case=name,positive=positive,expected_accept=positive,known_matrix=None if true is None else true.tolist(),true_probe_max_error_pixels=maxerr,registered_prediction_met=expected,source_path=s.as_posix(),source_sha256=sha(s),target_path=t.as_posix(),target_sha256=sha(t),candidate_sha256=sha(candidate),**metrics);dump(r/'metrics.json',row);rows.append(row);print(dict(case=name,status=metrics['status'],matches=metrics['mutual_ratio_matches'],check_p95=metrics['check_p95_pixels'],true_max=maxerr,expected=expected),flush=True)
dump(o/'summary.json',dict(status='pass_execution',K1='PASS_14_FIXTURES',K2='PASS_BOTH_KNOWN_POSITIVES' if all(r['registered_prediction_met'] for r in rows if r['positive']) else 'FAIL_OR_UNKNOWN',K3='PASS_ALL_THREE_NEGATIVE_REFUSALS' if all(r['registered_prediction_met'] for r in rows if not r['positive']) else 'FAIL_OR_UNKNOWN',joint_registered_control_readiness=all(r['registered_prediction_met'] for r in rows),cases=len(rows),positive_cases=2,negative_cases=3,body_seconds=time.monotonic()-start,source_free_only=True,no_native_or_knownscript_source_values_or_image_views=True,cv2_version=cv2.__version__))
print(load(o/'summary.json'))
