from pathlib import Path
import sys,time,subprocess
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from PIL import Image
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.imaging.image_patch_agreement import select_patches,pose_scores,assess
p=load('data/metadata/E458_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E458/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic();q=subprocess.run([sys.executable,'-m','unittest','tests.test_image_patch_agreement','tests.test_E458_working_pose'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 12 tests' in q.stderr
with Image.open(p['source_path']) as im:assert im.mode=='L' and im.size==(1536,1515);source=np.asarray(im).copy()
with Image.open(p['target_path']) as im:assert im.mode=='L' and im.size==(917,907);target=np.asarray(im).copy()
support=np.load(p['support_path'],allow_pickle=False);dump(o/'case_input.json',dict(case='frozen_native_candidate',source_path=p['source_path'],target_path=p['target_path'],support_path=p['support_path'],poses=p['poses'],source_free_only=False,existing_TRAIN_only=True))
selection=select_patches(source,support);np.savez_compressed(o/'selection.npz',**selection);summaries={}
for key,matrix in p['poses'].items():
    assert time.monotonic()-start<300;arrays,summary=pose_scores(selection,target,matrix);np.savez_compressed(o/('pose_'+key+'.npz'),**arrays);summaries[key]=summary
metrics=assess(selection,summaries['candidate'],summaries['wrong_shift64']);gap=None if summaries['candidate']['median_cell_score'] is None or summaries['nominal_published']['median_cell_score'] is None else summaries['candidate']['median_cell_score']-summaries['nominal_published']['median_cell_score'];P3='UNKNOWN' if gap is None else ('SUPPORTED_CANDIDATE_BEATS_NOMINAL_BY10PCT' if gap>=.1 else 'FAIL_SECONDARY_NOMINAL_GAP_PREDICTION');dump(o/'metrics.json',dict(poses=summaries,P3=P3,candidate_minus_nominal_cell_score=gap,**metrics));dump(o/'summary.json',dict(status='pass_execution',P1='SUPPORTED_NEW_PIXEL_AGREEMENT' if metrics['status']=='ACCEPT_PIXEL_AGREEMENT' else 'FAIL_OR_UNKNOWN',P3=P3,pixel_agreement_accepted=metrics['status']=='ACCEPT_PIXEL_AGREEMENT',E456_primary_refusal_preserved=True,manual_views=0,new_protected_class_transcription_values=0,no_fitting_or_pose_mask_threshold_search=True,no_outline_transfer_or_unit_truth=True,body_seconds=time.monotonic()-start));print(load(o/'metrics.json'))
