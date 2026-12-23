from pathlib import Path
import sys,time,json,re,importlib.metadata as md
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
P=load('data/metadata/E426_preregistration.json');verify_bindings(P['bindings']);verify_bindings(P['installed_runtime_hashes']);R=Path('results/E426/v1');R.mkdir(parents=True,exist_ok=False);start=time.monotonic();status='incomplete'
try:
    versions={k:md.version(k) for k in P['expected_versions']};assert versions==P['expected_versions'];dump(R/'runtime_identity.json',dict(versions=versions,executable=sys.executable,python=sys.version,shared_prerequisites_explicit=True))
    import numpy as np
    import torch
    torch.set_num_threads(1);torch.use_deterministic_algorithms(True)
    from coremltools.proto import Model_pb2
    from kraken.lib.vgsl import TorchVGSLModel
    from kraken.lib import layers
    from kraken.lib.models import TorchSeqRecognizer
    from kraken.lib.dataset.utils import ImageInputTransforms
    from tools.E426_parameter_fields import fields_flat,lstm_fields,assert_exact
    spec=Model_pb2.Model();spec.ParseFromString(Path(P['model']).read_bytes());meta=dict(spec.description.metadata.userDefined);model=TorchVGSLModel.load_model(Path(P['model']));model.nn.to('cpu');model.nn.eval()
    vgsl=meta['vgsl'];b,h,w,c=map(int,re.match(r'\[(\d+),(\d+),(\d+),(\d+)',vgsl).groups());assert tuple(model.input)==(b,c,h,w);assert model.codec.c2l==json.loads(meta['codec']);assert model.codec.is_valid
    assert all(model.user_metadata[k]==v for k,v in json.loads(meta.get('kraken_meta','{}')).items());dump(R/'model_metadata.json',dict(user_defined_metadata=meta,input=list(model.input),output=list(model.output),one_channel_mode=model.one_channel_mode,seg_type=model.seg_type,model_type=model.model_type,upstream_metrics_not_our_criterion=True,upstream_training_overlap='UNKNOWN_ANTICIPATED',protobuf_library_not_independent=True))
    state={k:v.detach().cpu().numpy().copy() for k,v in model.nn.state_dict().items()};np.savez(R/'loaded_parameters.npz',**state);covered=set();checks=[];directory=[]
    fields={z.name:z for z in spec.neuralNetwork.layers};assert len(fields)==len(spec.neuralNetwork.layers)
    def check(key,expected):
        assert key not in covered and key in state;assert_exact(state[key],expected);covered.add(key);checks.append(dict(parameter=key,shape=list(expected.shape),values=int(expected.size),SHA256=__import__('hashlib').sha256(expected.tobytes()).hexdigest()))
    for name,module in model.nn.named_modules():
        directory.append(dict(name=name,type=type(module).__name__,direct_parameter_names=[k for k,v in module.named_parameters(recurse=False)]))
        if isinstance(module,layers.ActConv2D):
            f=fields[name+'_conv'].convolution;check(name+'.co.weight',fields_flat(f.weights.floatValue,state[name+'.co.weight'].shape));check(name+'.co.bias',fields_flat(f.bias.floatValue,state[name+'.co.bias'].shape))
        elif isinstance(module,layers.LinSoftmax):
            f=fields[name+'_lin'].innerProduct;check(name+'.lin.weight',fields_flat(f.weights.floatValue,state[name+'.lin.weight'].shape));check(name+'.lin.bias',fields_flat(f.bias.floatValue,state[name+'.lin.bias'].shape))
        elif isinstance(module,layers.TransposedSummarizingRNN) and module.legacy is None and isinstance(module.layer,torch.nn.LSTM):
            f=fields[name];kind=f.WhichOneof('layer')
            if kind=='permute':
                matching=[z for z in spec.neuralNetwork.layers if list(z.input)==list(f.output)];assert len(matching)==1;f=matching[0];kind=f.WhichOneof('layer')
            if kind=='biDirectionalLSTM':directions=[('',f.biDirectionalLSTM.weightParams[0]),('_reverse',f.biDirectionalLSTM.weightParams[1])]
            elif kind=='uniDirectionalLSTM':directions=[('',f.uniDirectionalLSTM.weightParams)]
            else:raise ValueError('Unsupported recurrent field '+kind)
            for suffix,params in directions:
                prefix=name+'.layer.';assembled=lstm_fields(params,state[prefix+'weight_ih_l0'+suffix].shape,state[prefix+'weight_hh_l0'+suffix].shape,state[prefix+'bias_hh_l0'+suffix].shape)
                for key,value in assembled.items():check(prefix+key+'_l0'+suffix,value)
        if time.monotonic()-start>P['maximum_seconds']:raise TimeoutError('Cooperative loader deadline')
    uncovered=sorted(set(state)-covered);dump(R/'module_directory.json',directory);dump(R/'parameter_field_checks.json',checks);dump(R/'protobuf_layer_directory.json',[dict(name=z.name,kind=z.WhichOneof('layer'),inputs=list(z.input),outputs=list(z.output)) for z in spec.neuralNetwork.layers]);assert not uncovered,uncovered
    dump(R/'qualification_summary.json',dict(status='pass',predictions={'L1':'PASS','L2':'PASS_EXACT_FIELDS','L3':'PASS_PRIVATE_RECORD_HASHES','L4':'PASS'},parameters=len(state),values=sum(v.size for v in state.values()),all_parameters_covered=True,reader_imports_and_loader_only=True,no_forward_or_image_values=True));verify_bindings(P['bindings']);status='pass'
except BaseException as e:dump(R/'failure.json',dict(type=type(e).__name__,message=str(e)));raise
finally:dump(R/'producer_summary.json',dict(status=status,body_seconds=time.monotonic()-start,no_model_forward_or_training=True,CPU_parameters_no_requested_GPU_computation=True,no_corpus_or_graphic_exposure=True))
print(dict(status='pass',parameters=len(state),values=sum(v.size for v in state.values()),input=model.input),flush=True)
