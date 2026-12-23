from pathlib import Path
import sys,unicodedata
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
P=load('data/metadata/E430_preregistration.json');verify_bindings(P['bindings']);F=load('data/metadata/E430_completed_producer_binding_v1.json');verify_bindings(F['bindings']);L=load('data/metadata/E426_preregistration.json');verify_bindings(L['bindings']);verify_bindings(L['installed_runtime_hashes']);R=Path('results/E430/v1');records=load('results/E402/v1/training_records.json');rows=load(R/'case_manifest.json');assert len(rows)==96;ledger=load('results/E401/v1/source_role_ledger.json');assert all(ledger[r['row_index']]['role']=='TRAIN' for r in records)
import numpy as np
import torch
from PIL import Image
from kraken.lib.vgsl import TorchVGSLModel
from kraken.lib.models import TorchSeqRecognizer
from kraken.lib.codec import PytorchCodec
from kraken.lib.ctc_decoder import greedy_decoder
from kraken.lib.exceptions import KrakenEncodeException
torch.set_num_threads(1);torch.use_deterministic_algorithms(True);model=TorchVGSLModel.load_model(Path(L['model']));net=TorchSeqRecognizer(model,device='cpu');codec=PytorchCodec(model.codec.c2l,strict=True)
def distance(a,b):
    table=[[0]*(len(b)+1) for _ in range(len(a)+1)]
    for i in range(len(a)+1):table[i][0]=i
    for j in range(len(b)+1):table[0][j]=j
    for i in range(1,len(a)+1):
        for j in range(1,len(b)+1):table[i][j]=min(table[i-1][j]+1,table[i][j-1]+1,table[i-1][j-1]+(a[i-1]!=b[j-1]))
    return table[-1][-1]
def scoring(target,predicted):
    nt=unicodedata.normalize('NFD',target)
    return dict(raw_errors=len(target) if predicted is None else distance(target,predicted),raw_length=len(target),raw_exact=predicted is not None and target==predicted,valid_empty=predicted=='',NFD_errors=len(nt) if predicted is None else distance(nt,unicodedata.normalize('NFD',predicted)),NFD_length=len(nt),unreadable=predicted is None)
max_replay=0.;checked=[]
for ordinal,row in enumerate(rows):
    position=ordinal//3;kind=['source','white','median'][ordinal%3];record=records[position];assert row['position']==position and row['kind']==kind and row['row_index']==record['row_index'] and row['id']==record['id'];assert sha(record['raw_image_path'])==row['raw_sha256']
    with Image.open(record['raw_image_path']) as source:source.load();gray=source.convert('L');size=source.size
    median=int(np.median(np.asarray(gray)));assert size==tuple(row['raw_size']) and median==row['median_value'];image=gray if kind=='source' else Image.new('L',size,255 if kind=='white' else median);basewidth=int(size[0]*120/size[1]);width=basewidth*5//4;expected_geometry=dict(baseline_content_width=basewidth,stretched_content_width=width,pad_each_side=16,height=120,expected_output_T=(width+32)//8);assert row['geometry']==expected_geometry;pixels=np.asarray(image.resize((width,120),Image.Resampling.LANCZOS));expect=np.pad(pixels,((0,0),(16,16)),constant_values=255).astype(np.float32)[None,None]/np.float32(255);expect=expect.max()-expect;saved=np.load(row['array_path'],allow_pickle=False);assert np.array_equal(expect,saved['tensor'])
    with torch.inference_mode():actual,lens=net.forward(torch.from_numpy(expect))
    old=saved['probabilities'];d=float(np.max(np.abs(old-actual)));max_replay=max(max_replay,d);assert np.array_equal(old,actual);decoded=greedy_decoder(actual[0]);paths=[[int(a),int(b),int(c),float(d)] for a,b,c,d in decoded];assert paths==row['greedy_paths'];error=None
    try:prediction=''.join(z[0] for z in codec.decode(decoded))
    except KrakenEncodeException as e:prediction=None;error=str(e)
    assert prediction==row['prediction'] and error==row['strict_decode_error'];target=record['raw_text'] if kind=='source' else '';assert row['primary']==scoring(target,prediction)
    if kind=='source':
        assert row['mismatched']==scoring(records[P['donors'][position]]['raw_text'],prediction)
        for form,text in [('literal',target),('NFD',unicodedata.normalize('NFD',target))]:
            try:
                labels=codec.encode(text).tolist();minimum=len(labels)+sum(labels[i]==labels[i-1] for i in range(1,len(labels)));expected=dict(status='FEASIBLE' if actual.shape[2]>=minimum else 'TIMING_INFEASIBLE',labels=labels,minimum=minimum,T=actual.shape[2])
            except KrakenEncodeException as e:expected=dict(status='UNENCODABLE',error=str(e),labels=None,minimum=None,T=actual.shape[2])
            assert row['target_timing'][form]==expected
    else:assert row['mismatched'] is None and row['target_timing']=={}
    checked.append(dict(position=position,kind=kind,array_path=row['array_path'],probabilities_replayed_exact=True,tensor_reconstructed_exact=True))
    if ordinal%12==0:print(dict(audited_cases=ordinal+1),flush=True)
def total(items):
    n=sum(z['raw_length'] for z in items);e=sum(z['raw_errors'] for z in items);nn=sum(z['NFD_length'] for z in items);ne=sum(z['NFD_errors'] for z in items)
    return dict(lines=len(items),raw_target_codepoints=n,raw_edit_errors=e,raw_CER=e/n if n else None,raw_exact_lines=sum(z['raw_exact'] for z in items),valid_empty_decodes=sum(z['valid_empty'] for z in items),unreadable=sum(z['unreadable'] for z in items),NFD_target_codepoints=nn,NFD_edit_errors=ne,NFD_CER=ne/nn if nn else None)
metrics={k:total([r['primary'] for r in rows if r['kind']==k]) for k in ['source','white','median']};metrics['mismatched_source']=total([r['mismatched'] for r in rows if r['kind']=='source']);assert metrics==load(R/'endpoint_metrics.json');src=metrics['source'];baseline=load('results/E428/v1/endpoint_metrics.json')['source'];old16=next(r for r in load('results/E428/v1/case_manifest.json') if r['kind']=='source' and r['row_index']==16);new16=next(r for r in rows if r['kind']=='source' and r['row_index']==16);pred={'S1':'PASS' if sum(r['kind']=='source' and r['target_timing']['literal']['status']=='FEASIBLE' for r in rows)==32 else 'FAIL','S2':'PASS' if old16['primary']['raw_errors']-new16['primary']['raw_errors']>=.10*old16['primary']['raw_length'] else 'FAIL','S3':'PASS' if src['raw_edit_errors']/src['raw_target_codepoints']<=baseline['raw_edit_errors']/baseline['raw_target_codepoints']+.01 and src['unreadable']==0 else 'FAIL','S4':'PASS' if metrics['white']['valid_empty_decodes']==32 and metrics['median']['valid_empty_decodes']==32 and metrics['mismatched_source']['raw_CER']-src['raw_CER']>=.40 else 'FAIL','S5':'PASS_EXACT_REPLAY_AND_METRICS'};summary=load(R/'canary_summary.json');assert all(summary['predictions'][k]==v for k,v in pred.items() if k!='S5');original=dict(np.load('results/E426/v1/loaded_parameters.npz',allow_pickle=False));assert all(np.array_equal(v.detach().cpu().numpy(),original[k]) for k,v in model.nn.state_dict().items());verify_bindings(F['bindings']);dump(R/'independent_audit.json',dict(status='pass',predictions=pred,checked=checked,replay_max_abs=max_replay,joint_readiness=all(v.startswith('PASS') for v in pred.values()),metrics=metrics,shared_Pillow_and_codec_libraries_explicit=True,metric_DP_independent=True,no_new_rows_or_Parquetdecode_manual_native_protected_exposure=True));print(dict(status='pass',predictions=pred,replay_max=max_replay))
