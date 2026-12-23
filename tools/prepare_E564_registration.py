from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import registration_commit
old=Path('tools/verify_E442_native_registration.py')
if not old.exists():
    candidates=[p for p in Path('tools').glob('verify_E442*.py')];assert len(candidates)==1;old=candidates[0]
text=old.read_text(encoding='utf8').replace('E442','E564').replace('E564_completed_outputs_binding_v1.json','E564_output_freeze.json').replace('E441_OpenCV_runtime_v1.json','E563_runtime.json').replace("runtime['version']","runtime['cv2_version']").replace('E564_TRAIN_IMAGE_REGISTRATION_guard.json','E564_FIRST_NATIVE_OPTICAL_FRAME_PAIR_guard.json').replace("'Ran 12 tests'","'Ran 24 tests'").replace("['f85_f86']","['f1']")
start=text.index("frames=load(o/'working_frames.json')");end=text.index('replay=prepare_pair(*arrays)',start)
replacement='''frames=load(o/'working_frames.json');arrays=[]
for frame,key in zip(frames,['source','target']):
    spec=p[key];assert frame['source_path']==spec['path'] and frame['source_sha256']==sha(spec['path'])
    with Image.open(spec['path']) as im:
        im.load();w,h=im.size;assert [w,h]==spec['size'];L=max(w,h);ww=max(1,w*1536//L) if L>1536 else w;wh=max(1,h*1536//L) if L>1536 else h
        if key=='source':
            assert im.n_frames==1;raw=np.asarray(im,dtype=np.uint16).copy();assert hashlib.sha256(raw.tobytes()).hexdigest()==frame['decoded_uint16_sample_sha256'];hist=np.bincount(raw.ravel(),minlength=65536);cumulative=np.cumsum(hist);lo_rank=(raw.size-1)//100;hi_rank=((raw.size-1)*99+99)//100;low=int(np.searchsorted(cumulative,lo_rank,side='right'));high=int(np.searchsorted(cumulative,hi_rank,side='right'));tone=frame['tone'];assert low==tone['low_value'] and high==tone['high_value'] and lo_rank==tone['low_rank'] and hi_rank==tone['high_rank'];view=np.empty(raw.shape,np.uint8)
            for left in range(0,h,128):
                block=raw[left:left+128].astype(np.int64);view[left:left+128]=(np.minimum(np.maximum(block-low,0),high-low)*255//(high-low)).astype(np.uint8)
            gray=Image.fromarray(view);del raw,hist,cumulative,view
        else:
            assert im.mode=='RGB' and hashlib.sha256(im.tobytes()).hexdigest()==frame['decoded_RGB_pixel_bytes_sha256'];gray=im.convert('L')
        expected=np.asarray(gray.resize((ww,wh),Image.Resampling.LANCZOS) if (ww,wh)!=(w,h) else gray).copy()
    assert frame['working_size']==[ww,wh] and sha(frame['working_path'])==frame['working_sha256']
    with Image.open(frame['working_path']) as im:assert im.mode=='L';working=np.asarray(im).copy()
    assert np.array_equal(expected,working);arrays.append(working);sx,sy=ww/w,wh/h;assert np.allclose(frame['pixel_center_transform'],[[sx,0,(sx-1)/2],[0,sy,(sy-1)/2],[0,0,1]],rtol=0,atol=1e-15)
'''
text=text[:start]+replacement+text[end:];ast.parse(text);audit=Path('tools/verify_E564_native_pair.py');assert not audit.exists();audit.write_text(text,encoding='utf8');assert load('results/E563/retention_validation.json')['P4'] and load('data/metadata/folio_split.json')['f1']['split']=='train'
paths=['experiments/E564_FIRST_RAW_OPTICAL_NATIVE_FRAME_PROTOCOL.md','tools/run_E564_native_pair.py','tools/freeze_E564_outputs.py','tools/prepare_E564_registration.py',audit.as_posix(),old.as_posix(),'src/imaging/single_strip_u16.py','src/imaging/bounded_classic_tiff_directory.py','src/imaging/affine_frame_registration.py','tools/E442_image_frames.py','tests/test_single_strip_u16.py','tests/test_affine_frame_registration.py','tests/test_E442_image_frames.py','data/metadata/E563_runtime.json','results/E563/retention_validation.json','results/E562/independent_full_byte_audit.json','data/raw/E562_f1r_raw_optical/selected_raw.tif','data/images/E547/f1r_primary_original.jpg','data/metadata/folio_split.json'];t=Path('data/metadata/E564_preregistration.json');assert not t.exists();dump(t,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_first_native_optical_pixel_decode=True,bindings={s:sha(s) for s in paths},source=dict(path='data/raw/E562_f1r_raw_optical/selected_raw.tif',size=[8176,6132],page_label='f1r',role='TRAIN'),target=dict(path='data/images/E547/f1r_primary_original.jpg',size=[2972,3766],page_label='f1r',role='TRAIN'),maximum_working_side=1536,manual_views=0,maximum_seconds=120));registration_commit('E564',[s for s in paths if not s.startswith('data/raw/')]+[t.as_posix()],'Freeze first raw-optical TRAIN f1r frame trial with unchanged geometry and no manual view')
