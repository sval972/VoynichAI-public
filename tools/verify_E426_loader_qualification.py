from pathlib import Path
import sys,json,re,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
P=load('data/metadata/E426_preregistration.json');verify_bindings(P['bindings']);verify_bindings(P['installed_runtime_hashes']);R=Path('results/E426/v1');summary=load(R/'qualification_summary.json');assert summary['status']=='pass'
import numpy as np
from coremltools.proto import Model_pb2
s=Model_pb2.Model();s.ParseFromString(Path(P['model']).read_bytes());m=load(R/'model_metadata.json');assert dict(s.description.metadata.userDefined)==m['user_defined_metadata'];b,h,w,c=map(int,re.match(r'\[(\d+),(\d+),(\d+),(\d+)',m['user_defined_metadata']['vgsl']).groups());assert m['input']==[b,c,h,w]
state=np.load(R/'loaded_parameters.npz',allow_pickle=False);checks=load(R/'parameter_field_checks.json');assert len(checks)==len(state.files)==summary['parameters'] and sum(z['values'] for z in checks)==summary['values'];assert {z['parameter'] for z in checks}==set(state.files)
for z in checks:
    a=state[z['parameter']];assert a.dtype==np.float32 and list(a.shape)==z['shape'] and a.size==z['values'] and np.isfinite(a).all() and hashlib.sha256(a.tobytes()).hexdigest()==z['SHA256']
fields={z.name:z for z in s.neuralNetwork.layers};gates=['inputGate','forgetGate','blockInput','outputGate']
for key in state.files:
    a=state[key]
    if '.co.' in key:
        name,part=key.rsplit('.co.',1);f=fields[name+'_conv'].convolution;values=list(f.weights.floatValue if part=='weight' else f.bias.floatValue)
    elif '.lin.' in key:
        name,part=key.rsplit('.lin.',1);f=fields[name+'_lin'].innerProduct;values=list(f.weights.floatValue if part=='weight' else f.bias.floatValue)
    elif '.layer.' in key:
        name,part=key.rsplit('.layer.',1);field=fields[name]
        if field.WhichOneof('layer')=='permute':field=next(z for z in s.neuralNetwork.layers if list(z.input)==list(field.output))
        reverse=part.endswith('_reverse');arch=field.WhichOneof('layer');p=field.biDirectionalLSTM.weightParams[int(reverse)] if arch=='biDirectionalLSTM' else field.uniDirectionalLSTM.weightParams
        if part.startswith('bias_ih'):values=[0.0]*a.size
        else:
            suffix='WeightMatrix' if part.startswith('weight_ih') else 'RecursionMatrix' if part.startswith('weight_hh') else 'BiasVector';values=[v for g in gates for v in getattr(p,g+suffix).floatValue]
    else:raise AssertionError('Unknown mapped parameter')
    assert np.array_equal(a,np.array(values,dtype=np.float32).reshape(a.shape))
dump(R/'independent_audit.json',dict(status='pass',predictions=summary['predictions'],parameters=summary['parameters'],values=summary['values'],each_field_assembled_independently=True,protobuf_parser_shared_not_independent=True,no_kraken_loader_called_by_auditor=True,no_numerical_forward_or_recognition_claim=True));print(dict(status='pass',parameters=summary['parameters'],values=summary['values']))
