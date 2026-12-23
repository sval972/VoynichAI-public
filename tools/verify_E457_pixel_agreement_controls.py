from pathlib import Path
import sys,time
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from PIL import Image
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E457_pixel_control_frames import cases
from tools.E457_independent_patch_audit import audit_case
p=load('data/metadata/E457_preregistration.json');f=load('data/metadata/E457_completed_outputs_binding_v1.json');verify_bindings(p['bindings']);verify_bindings(f['bindings']);check_guard('E457_PIXEL_CONTROLS');o=Path('results/E457/v1');assert not (o/'independent_pixel_control_audit.json').exists();start=time.monotonic();rows=[]
for name,source,target,support,candidate,positive in cases():
    assert time.monotonic()-start<300;r=o/name;spec=load(r/'case_input.json');assert spec['positive']==positive and spec['poses']['candidate']==candidate.tolist();wrong=candidate.copy();wrong[0,2]+=64;assert spec['poses']['wrong_shift64']==wrong.tolist()
    for path,expected in [(spec['source_path'],source),(spec['target_path'],target)]:
        with Image.open(path) as im:assert np.array_equal(np.asarray(im),expected)
    assert np.array_equal(np.load(spec['support_path'],allow_pickle=False),support);result=audit_case(r);metrics=load(r/'metrics.json');met=(metrics['status']=='ACCEPT_PIXEL_AGREEMENT')==positive;assert met==metrics['registered_prediction_met'];result['prediction_met']=met;rows.append(result);print(dict(audited=name,decision=result['decision'],samples=result['scalar_target_samples']),flush=True)
s=load(o/'summary.json');assert s['joint_registered_control_readiness']==all(r['prediction_met'] for r in rows);assert 'Ran 8 tests' in (o/'fixtures.stderr.txt').read_text(encoding='utf8');verify_bindings(f['bindings']);dump(o/'independent_pixel_control_audit.json',dict(status='pass',K4='PASS_ALL_SCALAR_SAMPLE_CORRELATION_SELECTION_AND_GATE_CHECKS',cases=rows,scalar_target_samples=sum(r['scalar_target_samples'] for r in rows),scalar_patch_correlations=sum(r['scalar_patch_correlations'] for r in rows),max_sample_discrepancy=max(r['max_sample_discrepancy'] for r in rows),joint_registered_control_readiness=s['joint_registered_control_readiness'],shared_synthetic_generator_and_Pillow_decoder_explicit=True,scalar_bilinear_and_Pearson_and_statistics_separate=True,body_seconds=time.monotonic()-start,no_native_values_or_views=True));print(load(o/'independent_pixel_control_audit.json'))
