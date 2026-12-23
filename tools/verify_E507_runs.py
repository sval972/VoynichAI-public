from pathlib import Path
import sys,time,hashlib
sys.path.insert(0,str(Path.cwd()))
import numpy as np
import cv2
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E507_independent_run_audit import edge_zero_by_intervals,run_regex
p=load('data/metadata/E507_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E507_output_binding_v1.json')['bindings']);o=Path('results/E507/v1');start=time.monotonic();pixels=0;cases=0
for i,source in enumerate(p['sources']):
 assert time.monotonic()-start<300
 rgb=cv2.imdecode(np.frombuffer(Path(source).read_bytes(),np.uint8),cv2.IMREAD_COLOR)[:,:,::-1].copy();row=load(o/f'case_{i}.json');assert hashlib.sha256(rgb.tobytes()).hexdigest()==row['RGB_sha256'];mask=edge_zero_by_intervals(rgb);saved=np.load(o/f'case_{i}_conditional_exclusion.npz')['excluded'];assert np.array_equal(saved,mask) and hashlib.sha256(mask.tobytes()).hexdigest()==row['excluded_bitmap_sha256']
 lum=sum(rgb[:,:,k].astype(np.int32)*weight for k,weight in enumerate([299,587,114]));assert int(mask.sum())==row['diagnostic']['excluded_exact_zero_edge_pixels']
 for t,r in zip(p['thresholds'],row['diagnostic']['threshold_rows']):
  dark=lum<=1000*t;raw=run_regex(dark);conditional=run_regex(dark & ~mask);hit=int(mask[raw['row'],raw['start']:raw['end_exclusive']].sum()) if raw['length'] else 0
  assert r==dict(threshold=t,dark_pixels=int(dark.sum()),conditionally_retained_dark_pixels=int((dark & ~mask).sum()),raw_longest_run=raw,conditional_longest_run=conditional,raw_longest_run_excluded_pixels=hit,conditional_run_reduction=raw['length']-conditional['length']);cases+=1
 pixels+=int(rgb.shape[0]*rgb.shape[1]);print(dict(case=i,pixels=rgb.shape[0]*rgb.shape[1],exact_interval_and_regex_audit=True),flush=True)
dump(o/'independent_interval_regex_audit.json',dict(status='pass',sources=4,threshold_cases=cases,all_source_pixels_checked=pixels,production_components_and_runs_not_imported=True,possible_shared_image_decoder=True,body_seconds=time.monotonic()-start))
