from pathlib import Path
import sys,time,subprocess,hashlib
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from PIL import Image
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.imaging.horizontal_run_diagnostic import diagnose
p=load('data/metadata/E507_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E507/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic();q=subprocess.run([sys.executable,'-m','unittest','tests.test_horizontal_run_diagnostic'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 12 tests' in q.stderr;rows=[]
for i,source in enumerate(p['sources']):
 assert time.monotonic()-start<300
 with Image.open(source) as im:rgb=np.asarray(im.convert('RGB')).copy()
 r,excluded=diagnose(rgb,p['thresholds']);np.savez_compressed(o/f'case_{i}_conditional_exclusion.npz',excluded=excluded)
 row=dict(case=i,source=source,source_role=p['source_roles'][i],RGB_sha256=hashlib.sha256(rgb.tobytes()).hexdigest(),excluded_bitmap_sha256=hashlib.sha256(excluded.tobytes()).hexdigest(),diagnostic=r);dump(o/f'case_{i}.json',row);rows.append(row);print(dict(case=i,dimensions=r['dimensions'],excluded=r['excluded_exact_zero_edge_pixels'],raw_maxima=[z['raw_longest_run']['length'] for z in r['threshold_rows']],conditional_maxima=[z['conditional_longest_run']['length'] for z in r['threshold_rows']]),flush=True)
dump(o/'summary.json',dict(status='pass_execution',sources=4,threshold_cases=16,P3='SUPPORTED' if any(z['conditional_run_reduction']>0 for z in rows[0]['diagnostic']['threshold_rows']) else 'FAIL',excluded_pixels=sum(r['diagnostic']['excluded_exact_zero_edge_pixels'] for r in rows),total_source_pixels=sum(r['diagnostic']['dimensions'][0]*r['diagnostic']['dimensions'][1] for r in rows),body_seconds=time.monotonic()-start,no_script_classifier_or_native_measurement=True))
