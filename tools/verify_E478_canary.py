from pathlib import Path
import sys,unicodedata,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
P=load('data/metadata/E478_preregistration.json')
F=load('data/metadata/E478_completed_outputs_binding_v1.json')
verify_bindings(P['bindings']);verify_bindings(F['bindings']);check_guard('E478_NATIVE_TRANSFER')
L=load('data/metadata/E426_preregistration.json');verify_bindings(L['bindings']);verify_bindings(L['installed_runtime_hashes'])
R=Path('results/E478/v1');assert not (R/'independent_canary_audit.json').exists();start=time.monotonic()
import numpy as np
import torch
from PIL import Image
from kraken.lib.vgsl import TorchVGSLModel
from kraken.lib.models import TorchSeqRecognizer
from kraken.lib.codec import PytorchCodec
from kraken.lib.ctc_decoder import greedy_decoder
from kraken.lib.exceptions import KrakenEncodeException
torch.set_num_threads(1);torch.use_deterministic_algorithms(True)
model=TorchVGSLModel.load_model(Path(L['model']));net=TorchSeqRecognizer(model,device='cpu')
codec=PytorchCodec(model.codec.c2l,strict=True)
def distance(a,b):
    table=[[0]*(len(b)+1) for _ in range(len(a)+1)]
    for i in range(len(a)+1):table[i][0]=i
    for j in range(len(b)+1):table[0][j]=j
    for i in range(1,len(a)+1):
        for j in range(1,len(b)+1):
            table[i][j]=min(table[i-1][j]+1,table[i][j-1]+1,
                            table[i-1][j-1]+(a[i-1]!=b[j-1]))
    return table[-1][-1]
def scoring(target,predicted):
    nt=unicodedata.normalize('NFD',target)
    return dict(raw_errors=len(target) if predicted is None else distance(target,predicted),
       raw_length=len(target),raw_exact=predicted is not None and target==predicted,
       valid_empty=predicted=='',
       NFD_errors=len(nt) if predicted is None else distance(nt,unicodedata.normalize('NFD',predicted)),
       NFD_length=len(nt),unreadable=predicted is None)
records=load('results/E477/v1/complete_context_ledger.json');rows=load(R/'case_manifest.json')
assert len(records)==47 and len(rows)==141
checked=0;max_difference=0.
for position,record in enumerate(records):
    assert time.monotonic()-start<P['maximum_seconds']
    with np.load(record['artifact'],allow_pickle=False) as arrays:
        raw=arrays['rgb_float64']
        assert raw.dtype==np.float64 and np.isfinite(raw).all() and raw.min()>=0 and raw.max()<=255
        lower=raw.astype(np.int16)
        rgb=(lower+(raw-lower>=.5)).astype(np.uint8)
    gray=Image.fromarray(rgb).convert('L');size=gray.size;median=int(np.median(np.asarray(gray)))
    for ki,kind in enumerate(['source','white','median']):
        row=rows[3*position+ki]
        assert row['position']==position and row['kind']==kind
        assert row['source_ordinal']==record['plan']['source_ordinal'] and row['token_index']==record['plan']['token_index']
        assert row['raw_size']==list(size) and row['median_value']==median and row['model_updates']==0
        im=gray if kind=='source' else Image.new('L',size,255 if kind=='white' else median)
        pixels=np.asarray(im.resize((int(size[0]*120/size[1]),120),Image.Resampling.LANCZOS))
        expect=np.pad(pixels,((0,0),(16,16)),constant_values=255).astype(np.float32)[None,None]/np.float32(255)
        expect=expect.max()-expect
        with np.load(row['array_path'],allow_pickle=False) as saved:
            assert np.array_equal(expect,saved['tensor'])
            with torch.inference_mode():actual,lens=net.forward(torch.from_numpy(expect))
            old=saved['probabilities'];assert np.array_equal(old,actual)
            max_difference=max(max_difference,float(np.max(np.abs(old-actual))))
        decoded=greedy_decoder(actual[0]);error=None
        try:prediction=''.join(z[0] for z in codec.decode(decoded))
        except KrakenEncodeException as e:prediction=None;error=str(e)
        assert prediction==row['prediction'] and error==row['strict_decode_error']
        assert row['greedy_paths']==[[int(a),int(b),int(c),float(d)] for a,b,c,d in decoded]
        target=record['weak_source_token']['literal'] if kind=='source' else ''
        assert row['weak_target']==target and row['primary']==scoring(target,prediction)
        if kind=='source':
            assert row['mismatched']==scoring(records[P['donors'][position]]['weak_source_token']['literal'],prediction)
            timing={}
            for form,text in [('literal',target),('NFD',unicodedata.normalize('NFD',target))]:
                try:
                    labels=codec.encode(text).tolist()
                    minimum=len(labels)+sum(labels[i]==labels[i-1] for i in range(1,len(labels)))
                    timing[form]=dict(status='FEASIBLE' if actual.shape[2]>=minimum else 'TIMING_INFEASIBLE',
                                      labels=labels,minimum=minimum,T=actual.shape[2])
                except KrakenEncodeException as e:
                    timing[form]=dict(status='UNENCODABLE',error=str(e),labels=None,minimum=None,T=actual.shape[2])
            assert row['target_timing']==timing
        else:assert row['mismatched'] is None and row['target_timing']=={}
        checked+=1
    if (position+1)%8==0:print(dict(audited_cases=checked),flush=True)
def total(items):
    n=sum(z['raw_length'] for z in items);e=sum(z['raw_errors'] for z in items)
    nn=sum(z['NFD_length'] for z in items);ne=sum(z['NFD_errors'] for z in items)
    return dict(lines=len(items),raw_target_codepoints=n,raw_edit_errors=e,
       raw_CER=e/n if n else None,raw_exact_lines=sum(z['raw_exact'] for z in items),
       valid_empty_decodes=sum(z['valid_empty'] for z in items),unreadable=sum(z['unreadable'] for z in items),
       NFD_target_codepoints=nn,NFD_edit_errors=ne,NFD_CER=ne/nn if nn else None)
metrics={k:total([r['primary'] for r in rows if r['kind']==k]) for k in ['source','white','median']}
metrics['mismatched_source']=total([r['mismatched'] for r in rows if r['kind']=='source'])
assert metrics==load(R/'endpoint_metrics.json');src=metrics['source']
gates=dict(complete=len(rows)==141,
 weak_label_agreement=src['raw_CER']<=P['primary_weak_label_CER_limit'] and src['unreadable']==0,
 mismatch_gap=metrics['mismatched_source']['raw_CER']-src['raw_CER']>=P['mismatch_CER_gap'],
 blank_controls=metrics['white']['valid_empty_decodes']==metrics['median']['valid_empty_decodes']==47)
s=load(R/'canary_summary.json');assert s['gates']==gates and s['provisional_usefulness']==all(gates.values())
with np.load('results/E426/v1/loaded_parameters.npz',allow_pickle=False) as original:
    assert all(np.array_equal(v.detach().cpu().numpy(),original[k]) for k,v in model.nn.state_dict().items())
assert load('data/metadata/folio_split.json')['f85_f86']['split']=='train'
assert 'Ran 10 tests' in (R/'fixtures.stderr.txt').read_text(encoding='utf8')
verify_bindings(F['bindings'])
dump(R/'independent_canary_audit.json',dict(status='pass_implementation',cases_checked=checked,
 all_tensors_and_outputs_exactly_replayed=True,maximum_replay_difference=max_difference,
 independent_edit_distance_DP=True,weights_unchanged=True,gates=gates,
 provisional_usefulness=all(gates.values()),shared_model_codec_Pillow_greedy=True,
 native_labels_not_ground_truth=True,body_seconds=time.monotonic()-start))
print(load(R/'independent_canary_audit.json'))
