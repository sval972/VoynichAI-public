from pathlib import Path
import sys,subprocess,time
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from PIL import Image
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.imaging.oriented_sampling import sample_oriented
p=load('data/metadata/E477_preregistration.json');verify_bindings(p['bindings'])
o=Path('results/E477/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_E477_oriented_context_plan',
 'tests.test_oriented_sampling','tests.test_E456_exact_frame_chain'],capture_output=True,text=True)
(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8')
assert q.returncode==0 and 'Ran 16 tests' in q.stderr
with Image.open(p['original']) as image:
    image.load();assert image.mode=='RGB' and image.size==(7925,7268)
    rgb=np.asarray(image).copy()
labels=load('results/E473/v1/complete_weak_label_ledger.json')['vectors'];rows=[];written=0
for plan,label in zip(p['plan']['plans'],labels):
    assert time.monotonic()-start<p['maximum_seconds']
    assert plan['source_ordinal']==label['source_ordinal'] and plan['token_index']==label['tokenIdx']
    row=dict(plan=plan,weak_source_token=label['token'],annotation_source_tag=label['source'],
             physical_word_truth=False,manual_views=0)
    if plan['contained']:
        r=sample_oriented(rgb,plan['origin'],plan['along'],plan['across'],plan['size'])
        path=o/('context_'+str(plan['source_ordinal']).zfill(2)+'.npz')
        np.savez_compressed(path,**r);written+=path.stat().st_size
        assert written<=p['maximum_bytes']
        row.update(status='accepted_geometric_context',artifact=path.as_posix(),
                   pixel_count=int(r['rgb_float64'].shape[0]*r['rgb_float64'].shape[1]))
    else:row.update(status='refused_outside_pixel_center_support',artifact=None,pixel_count=0)
    rows.append(row)
    if len(rows)%8==0:dump(o/('checkpoint_'+str(len(rows)).zfill(2)+'.json'),
                          dict(completed_contexts=len(rows),bytes_written=written,body_seconds=time.monotonic()-start))
assert len(rows)==47;dump(o/'complete_context_ledger.json',rows)
dump(o/'summary.json',dict(status='pass_execution',contexts=47,
 accepted=sum(r['plan']['contained'] for r in rows),refused=sum(not r['plan']['contained'] for r in rows),
 shared_normal_bounds=p['plan']['shared_normal_bounds'],total_sampled_pixels=sum(r['pixel_count'] for r in rows),
 bytes_written=written,body_seconds=time.monotonic()-start,manual_views=0,weak_labels_not_truth=True,
 P2='SUPPORTED_ALL47_CONTAINED' if all(r['plan']['contained'] for r in rows) else 'FAIL_WITH_REFUSALS'))
print(load(o/'summary.json'))
