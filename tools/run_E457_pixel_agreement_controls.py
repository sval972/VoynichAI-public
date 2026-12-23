from pathlib import Path
from datetime import datetime,timezone
import sys,time,subprocess,hashlib
sys.path.insert(0,str(Path.cwd()))
import numpy as np,cv2
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E457_pixel_control_frames import cases
from src.imaging.image_patch_agreement import select_patches,pose_scores,assess
p=load('data/metadata/E457_preregistration.json');verify_bindings(p['bindings']);runtime=load('data/metadata/E441_OpenCV_runtime_v1.json');assert cv2.__version__==runtime['version']
for r in runtime['native_extensions']:assert hashlib.sha256(Path(r['path']).read_bytes()).hexdigest()==r['sha256']
o=Path('results/E457/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic();q=subprocess.run([sys.executable,'-m','unittest','tests.test_image_patch_agreement'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 8 tests' in q.stderr;rows=[]
for name,source,target,support,candidate,positive in cases():
    assert time.monotonic()-start<300;r=o/name;r.mkdir();Image.fromarray(source).save(r/'source.png');Image.fromarray(target).save(r/'target.png');np.save(r/'source_support.npy',support);wrong=candidate.copy();wrong[0,2]+=64;poses={'candidate':candidate,'wrong_shift64':wrong};dump(r/'case_input.json',dict(case=name,source_path=(r/'source.png').as_posix(),target_path=(r/'target.png').as_posix(),support_path=(r/'source_support.npy').as_posix(),poses={k:v.tolist() for k,v in poses.items()},positive=positive,source_free_only=True))
    selection=select_patches(source,support);np.savez_compressed(r/'selection.npz',**selection);summaries={}
    for key,matrix in poses.items():
        arrays,summary=pose_scores(selection,target,matrix);np.savez_compressed(r/('pose_'+key+'.npz'),**arrays);summaries[key]=summary
    metrics=assess(selection,summaries['candidate'],summaries['wrong_shift64']);met=(metrics['status']=='ACCEPT_PIXEL_AGREEMENT')==positive;row=dict(case=name,positive=positive,registered_prediction_met=met,poses=summaries,**metrics);dump(r/'metrics.json',row);rows.append(row);print(dict(case=name,status=metrics['status'],patches=metrics['fixed_patches'],cells=metrics['odd_cells'],candidate=summaries['candidate']['median_cell_score'],gap=metrics['median_paired_cell_gap'],met=met),flush=True)
dump(o/'summary.json',dict(status='pass_execution',K1='PASS_8_FIXTURES_SOURCE_FREE_SCOPE',K2='PASS_THREE_KNOWN_POSITIVES' if all(r['registered_prediction_met'] for r in rows if r['positive']) else 'FAIL_OR_UNKNOWN',K3='PASS_FIVE_NEGATIVE_OR_AMBIGUOUS_REFUSALS' if all(r['registered_prediction_met'] for r in rows if not r['positive']) else 'FAIL_OR_UNKNOWN',joint_registered_control_readiness=all(r['registered_prediction_met'] for r in rows),cases=8,body_seconds=time.monotonic()-start,no_native_values_or_views=True,shared_world_cases_not_independent_samples=True));print(load(o/'summary.json'))
