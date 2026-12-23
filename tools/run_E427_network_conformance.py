from pathlib import Path
import sys,time,copy,itertools,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
P=load('data/metadata/E427_preregistration.json');verify_bindings(P['bindings']);L=load('data/metadata/E426_preregistration.json');verify_bindings(L['bindings']);verify_bindings(L['installed_runtime_hashes']);R=Path('results/E427/v1');R.mkdir(parents=True,exist_ok=False);start=time.monotonic();status='incomplete'
try:
    import numpy as np
    import torch
    from PIL import Image
    from kraken.lib.vgsl import TorchVGSLModel
    from kraken.lib.dataset.utils import ImageInputTransforms
    from kraken.lib.ctc_decoder import greedy_decoder
    from kraken.lib.codec import PytorchCodec
    from tools.E427_numpy_network import forward_layers
    from tools.E427_torch_capture import capture
    torch.set_num_threads(1);torch.use_deterministic_algorithms(True)
    model=TorchVGSLModel.load_model(Path(L['model']));model.nn.eval();double=copy.deepcopy(model.nn).double().eval();meta=load('results/E426/v1/model_metadata.json');vgsl=meta['user_defined_metadata']['vgsl'];assert model.input==(1,1,120,0)
    params=dict(np.load('results/E426/v1/loaded_parameters.npz',allow_pickle=False));rng=np.random.default_rng(P['input_seed']);rows=[]
    for ordinal,width in enumerate(P['widths']):
        if time.monotonic()-start>P['maximum_seconds']:raise TimeoutError('Cooperative phase cap')
        x=np.zeros((1,P['height'],width),dtype=np.float32) if ordinal==0 else ((np.indices((P['height'],width)).sum(0)%2)[None].astype(np.float32) if ordinal==1 else rng.random((1,P['height'],width),dtype=np.float32))
        oracle=forward_layers(x,params,vgsl);a32,z32=capture(model.nn,torch.from_numpy(x[None]));a64,z64=capture(double,torch.from_numpy(x[None].astype(np.float64)));assert list(oracle)==list(a32)==list(a64)
        saved={'input_chw':x};checks=[]
        for name,expected in oracle.items():
            saved['numpy64_'+name]=expected;saved['cpu32_'+name]=a32[name];saved['cpu64_'+name]=a64[name];v32=a32[name][0];v64=a64[name][0];assert v32.shape==v64.shape==expected.shape
            d32=float(np.max(np.abs(v32-expected)));d64=float(np.max(np.abs(v64-expected)));finite=all(np.isfinite(a).all() for a in [expected,v32,v64]);checks.append(dict(layer=name,shape=list(expected.shape),cpu32_max_abs=d32,cpu64_max_abs=d64,finite=bool(finite),cpu32_pass=bool(finite and d32<=P['cpu32_tolerance']),cpu64_pass=bool(finite and d64<=P['cpu64_tolerance'])))
        path=R/('network_case_'+str(ordinal)+'.npz');np.savez(path,**saved);rows.append(dict(ordinal=ordinal,width=width,path=path.as_posix(),checks=checks));dump(R/'network_cases.json',rows);print(dict(case=ordinal,width=width,cpu32_max=max(z['cpu32_max_abs'] for z in checks),cpu64_max=max(z['cpu64_max_abs'] for z in checks)),flush=True)
    pixel_rng=np.random.default_rng(P['pixel_seed']);pixel_rows=[]
    transform=ImageInputTransforms(1,120,0,1,(16,0),False,False)
    for ordinal,(width,height,channels) in enumerate([(15,7,1),(19,8,3)]):
        source=pixel_rng.integers(0,256,size=(height,width) if channels==1 else (height,width,channels),dtype=np.uint8);im=Image.fromarray(source);actual=transform(im).detach().cpu().numpy();gray=im.convert('L');resized=gray.resize((int(width*120/height),120),Image.Resampling.LANCZOS);padded=np.pad(np.asarray(resized),((0,0),(16,16)),constant_values=255);expected=padded.astype(np.float32)[None]/np.float32(255);expected=expected.max()-expected
        path=R/('pixel_case_'+str(ordinal)+'.npz');np.savez(path,source=source,actual=actual,expected=expected);pixel_rows.append(dict(ordinal=ordinal,path=path.as_posix(),shape=list(actual.shape),exact=bool(np.array_equal(actual,expected))));dump(R/'pixel_cases.json',pixel_rows)
    codec=PytorchCodec({'a':[1],'b':[2]});decoder_rows=[]
    for length in range(8):
        for labels in itertools.product(range(3),repeat=length):
            probabilities=np.eye(3,dtype=np.float32)[list(labels)].T;decoded=greedy_decoder(probabilities);actual=''.join(z[0] for z in codec.decode(decoded));expected=[];previous=None
            for label in labels:
                if label!=previous and label:expected.append('ab'[label-1])
                previous=label
            decoder_rows.append(dict(labels=list(labels),actual=actual,expected=''.join(expected),exact=actual==''.join(expected)))
    assert len(decoder_rows)==3280;dump(R/'decoder_cases.json',decoder_rows);numerical=all(z['cpu32_pass'] and z['cpu64_pass'] for r in rows for z in r['checks']);predictions={'N1':'PASS' if numerical else 'FAIL','N2':'PENDING_INDEPENDENT_REPLAY','N3':'PASS' if all(z['exact'] for z in pixel_rows) else 'FAIL','N4':'PASS' if all(z['exact'] for z in decoder_rows) else 'FAIL','N5':'PASS'};dump(R/'qualification_summary.json',dict(status='complete',predictions=predictions,network_cases=len(rows),layers_per_case=len(rows[0]['checks']),pixel_cases=2,decoder_cases=3280,CPU64_control_does_not_regrade_CPU32_or_old_experiments=True));status='pass'
except BaseException as e:dump(R/'failure.json',dict(type=type(e).__name__,message=str(e)));raise
finally:dump(R/'producer_summary.json',dict(status=status,body_seconds=time.monotonic()-start,CPU_only_no_requested_GPU_computation=True,no_updates=True,no_corpus_or_graphic_exposure=True))
print(dict(status='complete',predictions=predictions),flush=True)
