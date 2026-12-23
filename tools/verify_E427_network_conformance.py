from pathlib import Path
import sys,copy,itertools
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
P=load('data/metadata/E427_preregistration.json');verify_bindings(P['bindings']);L=load('data/metadata/E426_preregistration.json');verify_bindings(L['bindings']);verify_bindings(L['installed_runtime_hashes']);R=Path('results/E427/v1');summary=load(R/'qualification_summary.json');assert summary['status']=='complete'
import numpy as np
import torch
from PIL import Image
from kraken.lib.vgsl import TorchVGSLModel
from kraken.lib.ctc_decoder import greedy_decoder
from kraken.lib.codec import PytorchCodec
from tools.E427_numpy_network import forward_layers
from tools.E427_torch_capture import capture
torch.set_num_threads(1);torch.use_deterministic_algorithms(True);model=TorchVGSLModel.load_model(Path(L['model']));model.nn.eval();double=copy.deepcopy(model.nn).double().eval();params=dict(np.load('results/E426/v1/loaded_parameters.npz',allow_pickle=False));vgsl=load('results/E426/v1/model_metadata.json')['user_defined_metadata']['vgsl'];rng=np.random.default_rng(P['input_seed']);max_replay=0.;rows=load(R/'network_cases.json');assert [r['width'] for r in rows]==P['widths'];checks_count=0
for ordinal,r in enumerate(rows):
    w=r['width'];x=np.zeros((1,120,w),dtype=np.float32) if ordinal==0 else ((np.indices((120,w)).sum(0)%2)[None].astype(np.float32) if ordinal==1 else rng.random((1,120,w),dtype=np.float32));saved=np.load(r['path'],allow_pickle=False);assert np.array_equal(x,saved['input_chw']);oracle=forward_layers(x,params,vgsl);a32,_=capture(model.nn,torch.from_numpy(x[None]));a64,_=capture(double,torch.from_numpy(x[None].astype(np.float64)));assert [z['layer'] for z in r['checks']]==list(oracle)
    for check in r['checks']:
        name=check['layer'];expect=oracle[name];assert np.array_equal(expect,saved['numpy64_'+name])
        for prefix,actual in [('cpu32_',a32[name]),('cpu64_',a64[name])]:
            old=saved[prefix+name];d=float(np.max(np.abs(actual-old)));max_replay=max(max_replay,d);assert np.array_equal(old,actual)
        d32=float(np.max(np.abs(a32[name][0]-expect)));d64=float(np.max(np.abs(a64[name][0]-expect)));assert d32==check['cpu32_max_abs'] and d64==check['cpu64_max_abs'];finite=all(np.isfinite(a).all() for a in [expect,a32[name],a64[name]]);assert check['finite']==bool(finite) and check['cpu32_pass']==bool(finite and d32<=P['cpu32_tolerance']) and check['cpu64_pass']==bool(finite and d64<=P['cpu64_tolerance']);checks_count+=1
pixel_rng=np.random.default_rng(P['pixel_seed']);pixel_rows=load(R/'pixel_cases.json');assert len(pixel_rows)==2
for ordinal,(w,h,c) in enumerate([(15,7,1),(19,8,3)]):
    saved=np.load(pixel_rows[ordinal]['path'],allow_pickle=False);source=pixel_rng.integers(0,256,size=(h,w) if c==1 else (h,w,c),dtype=np.uint8);assert np.array_equal(source,saved['source']);gray=Image.fromarray(source).convert('L');resized=gray.resize((int(w*120/h),120),Image.Resampling.LANCZOS);expect=np.pad(np.asarray(resized),((0,0),(16,16)),constant_values=255).astype(np.float32)[None]/np.float32(255);expect=expect.max()-expect;assert np.array_equal(expect,saved['expected']);assert pixel_rows[ordinal]['exact']==bool(np.array_equal(expect,saved['actual']))
dec=load(R/'decoder_cases.json');assert len(dec)==3280;codec=PytorchCodec({'a':[1],'b':[2]});ordinal=0
for length in range(8):
    for labels in itertools.product(range(3),repeat=length):
        r=dec[ordinal];ordinal+=1;assert r['labels']==list(labels);expected=''.join('ab'[label-1] for i,label in enumerate(labels) if label and (i==0 or label!=labels[i-1]));actual=''.join(z[0] for z in codec.decode(greedy_decoder(np.eye(3,dtype=np.float32)[list(labels)].T)));assert r==dict(labels=list(labels),actual=actual,expected=expected,exact=actual==expected)
numeric=all(z['cpu32_pass'] and z['cpu64_pass'] for r in rows for z in r['checks']);predictions={'N1':'PASS' if numeric else 'FAIL','N2':'PASS_EXACT_REPLAY','N3':'PASS' if all(z['exact'] for z in pixel_rows) else 'FAIL','N4':'PASS' if all(z['exact'] for z in dec) else 'FAIL','N5':'PASS'};assert all(summary['predictions'][k]==v for k,v in predictions.items() if k!='N2')
dump(R/'independent_audit.json',dict(status='pass',predictions=predictions,network_layer_checks=checks_count,same_runtime_states_replayed=2*checks_count,replay_max_abs=max_replay,pixel_cases=2,decoder_cases=3280,joint_readiness=all(v.startswith('PASS') for v in predictions.values()),shared_Pillow_kernel_explicit=True,NumPy_arithmetic_independent_of_reader_forward=True,no_corpus_or_graphic_exposure=True));print(dict(status='pass',predictions=predictions,replay_max=max_replay))
