from pathlib import Path
import sys,time,unicodedata
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E428_canary_metrics import score,aggregate,minimum
from tools.E430_width_geometry import resized
import subprocess
P=load('data/metadata/E430_preregistration.json');verify_bindings(P['bindings']);L=load('data/metadata/E426_preregistration.json');verify_bindings(L['bindings']);verify_bindings(L['installed_runtime_hashes']);R=Path('results/E430/v1');R.mkdir(parents=True,exist_ok=False);start=time.monotonic();status='incomplete';outputs=[]
try:
    q=subprocess.run([sys.executable,'-m','unittest','tests.test_E430_width_geometry','tests.test_E428_canary_metrics'],capture_output=True,text=True);(R/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 12 tests' in q.stderr
    import numpy as np
    import torch
    from PIL import Image
    from kraken.lib.vgsl import TorchVGSLModel
    from kraken.lib.models import TorchSeqRecognizer
    from torchvision import transforms
    from kraken.lib import functional_im_transforms as F_t
    from kraken.lib.codec import PytorchCodec
    from kraken.lib.ctc_decoder import greedy_decoder
    from kraken.lib.exceptions import KrakenEncodeException
    torch.set_num_threads(1);torch.use_deterministic_algorithms(True);model=TorchVGSLModel.load_model(Path(L['model']));recognizer=TorchSeqRecognizer(model,device='cpu');codec=PytorchCodec(model.codec.c2l,strict=True);transform=transforms.Compose([transforms.Pad((16,0),fill=255),transforms.ToTensor(),transforms.Lambda(F_t.tensor_invert)])
    records=load('results/E402/v1/training_records.json');indices=load('results/E401/v1/pilot_row_selection.json')['row_indices'];ledger=load('results/E401/v1/source_role_ledger.json');assert [r['row_index'] for r in records]==indices and len(records)==32 and all(ledger[i]['role']=='TRAIN' for i in indices)
    for position,record in enumerate(records):
        assert record['target_codepoints']==[ord(c) for c in record['raw_text']]
        with Image.open(record['raw_image_path']) as source:
            source.load();image=source.copy();gray=image.convert('L');median=int(np.median(np.asarray(gray)))
        for kind,im in [('source',image),('white',Image.new('L',image.size,255)),('median',Image.new('L',image.size,median))]:
            if time.monotonic()-start>P['maximum_seconds']:raise TimeoutError('Cooperative canary deadline')
            prepared,geometry=resized(im);tensor=transform(prepared).unsqueeze(0)
            with torch.inference_mode():probs,lens=recognizer.forward(tensor)
            assert probs.shape[2]==geometry['expected_output_T']
            assert probs.dtype==np.float32 and probs.shape[0]==1 and probs.shape[1]==252 and np.isfinite(probs).all() and np.max(np.abs(probs.sum(1)-1))<=1e-5
            path=R/('case_'+str(position).zfill(2)+'_'+kind+'.npz');np.savez_compressed(path,tensor=tensor.detach().cpu().numpy(),probabilities=probs);decoded=greedy_decoder(probs[0]);error=None
            try:prediction=''.join(z[0] for z in codec.decode(decoded))
            except KrakenEncodeException as e:prediction=None;error=str(e)
            target=record['raw_text'] if kind=='source' else '';primary=score(target,prediction);mismatched=score(records[P['donors'][position]]['raw_text'],prediction) if kind=='source' else None;timing={}
            if kind=='source':
                for form,text in [('literal',target),('NFD',unicodedata.normalize('NFD',target))]:
                    try:
                        labels=codec.encode(text).tolist();m=minimum(labels);timing[form]=dict(status='FEASIBLE' if probs.shape[2]>=m else 'TIMING_INFEASIBLE',labels=labels,minimum=m,T=probs.shape[2])
                    except KrakenEncodeException as e:timing[form]=dict(status='UNENCODABLE',error=str(e),labels=None,minimum=None,T=probs.shape[2])
            row=dict(position=position,row_index=record['row_index'],id=record['id'],role='TRAIN' if kind=='source' else 'SYNTHETIC_TRAIN_BACKGROUND',kind=kind,raw_path=record['raw_image_path'],raw_sha256=sha(record['raw_image_path']),raw_size=list(image.size),median_value=median,array_path=path.as_posix(),prediction=prediction,strict_decode_error=error,greedy_paths=[[int(a),int(b),int(c),float(d)] for a,b,c,d in decoded],primary=primary,mismatched=mismatched,target_timing=timing,model_updates=0,geometry=geometry)
            outputs.append(row);dump(R/'case_manifest.json',outputs)
            used=sum(p.stat().st_size for p in R.rglob('*') if p.is_file())
            if used>P['artifact_cap_bytes']:raise RuntimeError('Observed artifact cap')
        print(dict(position=position,row_index=record['row_index'],completed_cases=len(outputs)),flush=True)
    metrics={kind:aggregate([r['primary'] for r in outputs if r['kind']==kind]) for kind in ['source','white','median']};metrics['mismatched_source']=aggregate([r['mismatched'] for r in outputs if r['kind']=='source']);src=metrics['source'];mismatch=metrics['mismatched_source'];baseline=load('results/E428/v1/endpoint_metrics.json')['source'];oldrows=load('results/E428/v1/case_manifest.json');old16=next(r for r in oldrows if r['kind']=='source' and r['row_index']==16);new16=next(r for r in outputs if r['kind']=='source' and r['row_index']==16);predictions={'S1':'PASS' if all(r['target_timing']['literal']['status']=='FEASIBLE' for r in outputs if r['kind']=='source') else 'FAIL','S2':'PASS' if (old16['primary']['raw_errors']-new16['primary']['raw_errors'])/old16['primary']['raw_length']>=.10 else 'FAIL','S3':'PASS' if src['raw_CER']<=baseline['raw_CER']+.01 and src['unreadable']==0 else 'FAIL','S4':'PASS' if metrics['white']['valid_empty_decodes']==metrics['median']['valid_empty_decodes']==32 and mismatch['raw_CER']-src['raw_CER']>=.40 else 'FAIL','S5':'PENDING_INDEPENDENT_AUDIT'}
    original=dict(np.load('results/E426/v1/loaded_parameters.npz',allow_pickle=False));assert all(np.array_equal(v.detach().cpu().numpy(),original[k]) for k,v in model.nn.state_dict().items());dump(R/'endpoint_metrics.json',metrics);dump(R/'canary_summary.json',dict(status='complete_pending_audit',predictions=predictions,source_rows=32,cases=96,raw_targets_preserved=True,NFD_secondary_only=True,upstream_training_overlap='UNKNOWN_ANTICIPATED',not_fresh_generalization=True,no_native_or_protected_evaluation=True));status='pass'
except BaseException as e:dump(R/'failure.json',dict(type=type(e).__name__,message=str(e),completed_cases=len(outputs)));raise
finally:dump(R/'producer_summary.json',dict(status=status,body_seconds=time.monotonic()-start,completed_cases=len(outputs),artifact_bytes=sum(p.stat().st_size for p in R.rglob('*') if p.is_file()),model_updates=0,CPU_only_no_requested_GPU_computation=True,no_new_rows_or_Parquetdecode_or_manual_views=True,no_native_or_protected_values=True))
print(dict(status='complete',metrics=metrics,predictions=predictions),flush=True)
