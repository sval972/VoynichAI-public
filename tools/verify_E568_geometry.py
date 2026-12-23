from pathlib import Path
import sys,hashlib
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E568_independent_geometry_core import audit_geometry
for s in ['data/metadata/E568_geometry_binding.json','data/metadata/E568_geometry_output_freeze.json']:verify_bindings(load(s)['bindings'])
check_guard('E568_TWO_FIXED_NATIVE_FRAME_GEOMETRY');p=load('data/metadata/E568_geometry_binding.json');summary=load('results/E568/geometry/summary.json');rows=[]
for spec,s in zip(p['sources'],summary['rows']):
    root=Path(spec['root']);assert spec['identity']==s['identity']
    if s['status']=='REFUSED_FIXED_CONTRAST_FLAT':
        with Image.open(spec['raw_path']) as im:im.load();raw=np.asarray(im,dtype=np.uint16);values=np.bincount(raw.ravel(),minlength=65536);cumulative=np.cumsum(values);lo=int(np.searchsorted(cumulative,(raw.size-1)//100,side='right'));hi=int(np.searchsorted(cumulative,((raw.size-1)*99+99)//100,side='right'));assert lo==hi and hashlib.sha256(raw.tobytes()).hexdigest()==s['source_sample_SHA256'];rows.append(dict(identity=s['identity'],candidate_geometry_accepted=False,flat_interval_independently_confirmed=True));continue
    frames=load(root/'working_frames.json');arrays=[]
    for frame in frames:
        assert sha(frame['source_path'])==frame['source_sha256']
        with Image.open(frame['source_path']) as im:
            im.seek(0);im.load();assert im.n_frames==1 and list(im.size)==frame['original_size'];raw=np.asarray(im,dtype=np.uint16).copy();assert hashlib.sha256(raw.tobytes()).hexdigest()==frame['decoded_uint16_sample_sha256']
        w,h=frame['original_size'];ww,wh=frame['working_size'];assert [ww,wh]==[max(1,w*1536//max(w,h)),max(1,h*1536//max(w,h))];hist=np.bincount(raw.ravel(),minlength=65536);cumulative=np.cumsum(hist);lo_rank=(raw.size-1)//100;hi_rank=((raw.size-1)*99+99)//100;lo=int(np.searchsorted(cumulative,lo_rank,side='right'));hi=int(np.searchsorted(cumulative,hi_rank,side='right'));tone=frame['tone'];assert [lo_rank,hi_rank,lo,hi]==[tone['low_rank'],tone['high_rank'],tone['low_value'],tone['high_value']];view=np.empty(raw.shape,np.uint8)
        for left in range(0,h,128):view[left:left+128]=(np.minimum(np.maximum(raw[left:left+128].astype(np.int64)-lo,0),hi-lo)*255//(hi-lo)).astype(np.uint8)
        expected=np.asarray(Image.fromarray(view).resize((ww,wh),Image.Resampling.LANCZOS));del raw,view,hist,cumulative
        with Image.open(frame['working_path']) as im:assert im.mode=='L';actual=np.asarray(im).copy()
        assert np.array_equal(expected,actual) and sha(frame['working_path'])==frame['working_sha256'];arrays.append(actual);sx,sy=ww/w,wh/h;assert np.allclose(frame['pixel_center_transform'],[[sx,0,(sx-1)/2],[0,sy,(sy-1)/2],[0,0,1]],rtol=0,atol=1e-15)
    result=audit_geometry(root,frames,arrays);assert result['candidate_geometry_accepted']==s['candidate_geometry_accepted'];rows.append(dict(identity=s['identity'],**result))
assert len(rows)==2 and summary['P3']==all(r['candidate_geometry_accepted'] for r in rows);dump(Path('results/E568/independent_geometry_audit.json'),dict(status='pass_scoped_two_label_geometry_and_raw_pixels',P3=summary['P3'],rows=rows,raw_samples_Pillow_and_histogram_tone_checks=True,shared_OpenCV_replay_and_Pillow_kernels_disclosed=True,no_manual_views_or_unit_truth=True));print(dict(status='pass',P3=summary['P3']))
