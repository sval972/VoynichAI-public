from pathlib import Path
import sys,time,unittest,hashlib
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E408_reader_diagnostics import statistics,geometry
from src.imaging.ctc_numpy import loss_gradient
reg=load('data/metadata/E408_preregistration.json');verify_bindings(reg['bindings']);start=time.perf_counter();R=Path('results/E408/v1');assert not R.exists();R.mkdir(parents=True);t=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromName('tests.test_E408_reader_diagnostics'));assert t.wasSuccessful() and t.testsRun==5
dump(R/'fixtures.json',dict(tests=5,errors=0,failures=0));records=load('results/E402/v1/training_records.json');assert len(records)==32 and records[0]['row_index']==2 and all(z['role']=='TRAIN' for z in records);g=[geometry(z) for z in records];dump(R/'geometry.json',g);stats=[];gradients=[]
for stage in ['initial','endpoint']:
    logits=dict(np.load('results/E405/v1/'+stage+'_logits.npz'))
    for arm in ['paired','mispaired']:
        for kind in ['source','white','median']:
            for record in records:
                i=record['row_index'];key=arm+'_'+kind+'_row_'+str(i);a=logits[key];z=dict(stage=stage,arm=arm,kind=kind,row_index=i,statistics=statistics(a))
                if kind=='source':z.update(max_absolute_source_white_logit_difference=float(abs(a-logits[arm+'_white_row_'+str(i)]).max()),max_absolute_source_median_logit_difference=float(abs(a-logits[arm+'_median_row_'+str(i)]).max()))
                stats.append(z)
                if stage=='endpoint' and kind=='source':
                    loss,gradient=loss_gradient(a,record['target_labels']);empty_loss,empty_gradient=loss_gradient(a,[]);gradients.append(dict(arm=arm,row_index=i,source_CTC_per_target=loss/len(record['target_labels']),source_logit_gradient_norm_per_target=float(np.linalg.norm(gradient)/len(record['target_labels'])),empty_loss_per_frame=empty_loss/len(a),empty_gradient_norm=float(np.linalg.norm(empty_gradient))))
                assert time.perf_counter()-start<180
dump(R/'all_emission_statistics.json',stats);dump(R/'endpoint_source_gradients.json',gradients)
first=records[0];assert sha(first['raw_image_path'])==first['raw_image_sha256']
with Image.open(first['raw_image_path']) as image:
    image.load();assert list(image.size)==first['source_size'];mode=image.mode;pixels=image.tobytes();pixelsha=hashlib.sha256(pixels).hexdigest();image.save(R/'first_TRAIN_whole_source.png',format='PNG')
with Image.open(R/'first_TRAIN_whole_source.png') as check:assert check.mode==mode and list(check.size)==first['source_size'] and check.tobytes()==pixels
dump(R/'graphic_preparation.json',dict(row_index=2,source_id=first['id'],original_path=first['raw_image_path'],original_sha256=first['raw_image_sha256'],full_png_path=(R/'first_TRAIN_whole_source.png').as_posix(),full_png_sha256=sha(R/'first_TRAIN_whole_source.png'),mode=mode,source_size=first['source_size'],decoded_pixel_sha256=pixelsha,exact_unmodified_pixel_roundtrip=True,manual_views_so_far=0,planned_whole_image_views=1,source_text_primed_from_E402=True,no_new_labels_or_protected_values=True))
endpoint=[z for z in stats if z['stage']=='endpoint' and z['kind']=='source'];pred=dict(D1='PASS' if all(z['statistics']['blank_argmax_frames']==z['statistics']['frames'] for z in endpoint) else 'FAIL',D2='SUPPORTED' if all(z['max_absolute_source_white_logit_difference']>0 and z['max_absolute_source_median_logit_difference']>0 for z in endpoint) else 'NOT_ESTABLISHED',D3='SUPPORTED' if all(z['source_logit_gradient_norm_per_target']>0 for z in gradients) else 'NOT_ESTABLISHED',D4='PENDING_SINGLE_GRAPHIC_VIEW')
dump(R/'producer_summary.json',dict(status='complete_pending_manual_view_and_audit',emission_cases=384,source_endpoint_gradients=64,geometry_cases=32,predictions=pred,no_source_layout_cause_or_reading_claim=True,seconds=time.perf_counter()-start,artifact_bytes=sum(p.stat().st_size for p in R.rglob('*') if p.is_file())));assert sum(p.stat().st_size for p in R.rglob('*') if p.is_file())<reg['artifact_cap_bytes'];print(load(R/'producer_summary.json'))
