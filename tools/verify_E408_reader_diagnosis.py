from pathlib import Path
import sys,time,hashlib
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.imaging.ctc_numpy import loss_gradient
verify_bindings(load('data/metadata/E408_audit_freeze_v1.json')['bindings']);reg=load('data/metadata/E408_preregistration.json');verify_bindings(reg['bindings']);R=Path('results/E408/v1');start=time.perf_counter();records=load('results/E402/v1/training_records.json');given=load(R/'all_emission_statistics.json');gradients=load(R/'endpoint_source_gradients.json');geometry=load(R/'geometry.json');position=0;gposition=0;maxdiff=0.
for record,g in zip(records,geometry):
    w,h=record['view_size'];t=record['target_labels'];minimum=len(t)+sum(t[j]==t[j-1] for j in range(1,len(t)));assert g==dict(row_index=record['row_index'],source_size=record['source_size'],view_size=[w,h],raw_codepoint_count=len(t),view_width_per_raw_codepoint=w/len(t),old_T=w//2,new_T=w,minimum_CTC_frames=minimum,old_E402_status=record['status'],old_feasible=w//2>=minimum,new_feasible=w>=minimum,ratio_not_glyph_width=True)
for stage in ['initial','endpoint']:
    logits=dict(np.load('results/E405/v1/'+stage+'_logits.npz'))
    for arm in ['paired','mispaired']:
        for kind in ['source','white','median']:
            for record in records:
                i=record['row_index'];a=logits[arm+'_'+kind+'_row_'+str(i)];b=a-np.max(a,axis=1)[:,None];denominator=np.sum(np.exp(b),axis=1)[:,None];p=np.exp(b)/denominator;lp=b-np.log(denominator)
                expected=dict(frames=len(a),blank_argmax_frames=int(np.count_nonzero(np.argmax(a,axis=1)==0)),mean_blank_probability=float(np.average(p[:,0])),min_blank_probability=float(np.min(p[:,0])),max_blank_probability=float(np.max(p[:,0])),mean_largest_nonblank_probability=float(np.average(np.max(p[:,1:],axis=1))),mean_entropy_nats=float(np.average(np.sum(-p*lp,axis=1))))
                z=given[position];position+=1;assert (z['stage'],z['arm'],z['kind'],z['row_index'])==(stage,arm,kind,i)
                for k,v in expected.items():maxdiff=max(maxdiff,abs(v-z['statistics'][k]));assert abs(v-z['statistics'][k])<=1e-12
                if kind=='source':
                    assert z['max_absolute_source_white_logit_difference']==float(np.max(np.abs(a-logits[arm+'_white_row_'+str(i)]))) and z['max_absolute_source_median_logit_difference']==float(np.max(np.abs(a-logits[arm+'_median_row_'+str(i)])))
                    if stage=='endpoint':
                        loss,g=loss_gradient(a,record['target_labels']);el,eg=loss_gradient(a,[]);expected=dict(arm=arm,row_index=i,source_CTC_per_target=loss/len(record['target_labels']),source_logit_gradient_norm_per_target=float(np.sqrt(np.sum(g*g))/len(record['target_labels'])),empty_loss_per_frame=el/len(a),empty_gradient_norm=float(np.sqrt(np.sum(eg*eg))));got=gradients[gposition];gposition+=1
                        for k,v in expected.items():
                            if isinstance(v,str):assert got[k]==v
                            else:assert abs(v-got[k])<=1e-12
                assert time.perf_counter()-start<180
assert position==len(given)==384 and gposition==len(gradients)==64 and len(geometry)==32
prep=load(R/'graphic_preparation.json');obs=load(R/'manual_graphic_observation.json');first=records[0];assert first['row_index']==prep['row_index']==obs['row_index']==2 and obs['whole_source_images_viewed']==1 and obs['other_source_or_derived_images_viewed']==0 and obs['text_already_primed_from_E402']
assert sha(first['raw_image_path'])==prep['original_sha256']==first['raw_image_sha256'] and sha(prep['full_png_path'])==prep['full_png_sha256']
with Image.open(first['raw_image_path']) as source,Image.open(prep['full_png_path']) as copy:
    assert source.mode==copy.mode==prep['mode'] and list(source.size)==list(copy.size)==prep['source_size'] and source.tobytes()==copy.tobytes();assert hashlib.sha256(source.tobytes()).hexdigest()==prep['decoded_pixel_sha256']
endpoint=[z for z in given if z['stage']=='endpoint' and z['kind']=='source'];pred=dict(D1='PASS' if all(z['statistics']['blank_argmax_frames']==z['statistics']['frames'] for z in endpoint) else 'FAIL',D2='SUPPORTED' if all(z['max_absolute_source_white_logit_difference']>0 and z['max_absolute_source_median_logit_difference']>0 for z in endpoint) else 'NOT_ESTABLISHED',D3='SUPPORTED' if all(z['source_logit_gradient_norm_per_target']>0 for z in gradients) else 'NOT_ESTABLISHED',D4=obs['D4']);summary=load(R/'producer_summary.json');assert all(pred[k]==summary['predictions'][k] for k in ['D1','D2','D3'])
rangeof=lambda values:dict(minimum=min(values),maximum=max(values))
diagnostic_ranges=dict(endpoint_source_mean_blank_probability=rangeof([z['statistics']['mean_blank_probability'] for z in endpoint]),endpoint_source_white_max_logit_difference=rangeof([z['max_absolute_source_white_logit_difference'] for z in endpoint]),endpoint_source_logit_gradient_norm_per_target=rangeof([z['source_logit_gradient_norm_per_target'] for z in gradients]),view_width_per_raw_codepoint=rangeof([z['view_width_per_raw_codepoint'] for z in geometry]))
dump(R/'independent_validation.json',dict(status='pass',emission_statistics_checked=384,qualified_reference_gradients_checked=64,geometry_cases_checked=32,maximum_statistic_difference=maxdiff,predictions=pred,diagnostic_ranges=diagnostic_ranges,one_primed_manual_graphic_view_and_exact_pixel_copy=True,independent_reading_not_verified=True,no_causal_attribution_new_fitting_or_protected_values=True,seconds=time.perf_counter()-start));print(load(R/'independent_validation.json'))
