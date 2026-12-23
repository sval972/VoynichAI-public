from pathlib import Path
import sys,time,unicodedata
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E428_canary_metrics import score,aggregate,minimum
import subprocess
P=load('data/metadata/E432_preregistration.json');verify_bindings(P['bindings']);X=load('data/metadata/E432_extracted_binding_v1.json');verify_bindings(X['bindings']);assert load('results/E432/source_v1/independent_source_audit.json')['status']=='pass';L=load('data/metadata/E426_preregistration.json');verify_bindings(L['bindings']);verify_bindings(L['installed_runtime_hashes']);R=Path('results/E432/prediction_v1');R.mkdir(parents=True,exist_ok=False);start=time.monotonic();status='incomplete';outputs=[]
try:
    q=subprocess.run([sys.executable,'-m','unittest','tests.test_E432_validation_selection','tests.test_E428_canary_metrics'],capture_output=True,text=True);(R/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 12 tests' in q.stderr
    import numpy as np
    import torch
    from PIL import Image
    from kraken.lib.vgsl import TorchVGSLModel
    from kraken.lib.models import TorchSeqRecognizer
    from kraken.lib.dataset.utils import ImageInputTransforms
    from kraken.lib.codec import PytorchCodec
    from kraken.lib.ctc_decoder import greedy_decoder
    from kraken.lib.exceptions import KrakenEncodeException
    torch.set_num_threads(1);torch.use_deterministic_algorithms(True);model=TorchVGSLModel.load_model(Path(L['model']));recognizer=TorchSeqRecognizer(model,device='cpu');codec=PytorchCodec(model.codec.c2l,strict=True);transform=ImageInputTransforms(1,120,0,1,(16,0),False,False)
    records=load('results/E432/source_v1/validation_records.json');indices=P['validation_indices'];ledger=load('results/E401/v1/source_role_ledger.json');assert [r['row_index'] for r in records]==indices and len(records)==5 and all(ledger[i]['role']=='VAL' for i in indices)
    for position,record in enumerate(records):
        assert record['target_codepoints']==[ord(c) for c in record['raw_text']]
        with Image.open(record['raw_image_path']) as source:
            source.load();image=source.copy();gray=image.convert('L');median=int(np.median(np.asarray(gray)))
        for kind,im in [('source',image),('white',Image.new('L',image.size,255)),('median',Image.new('L',image.size,median))]:
            if time.monotonic()-start>P['maximum_seconds']:raise TimeoutError('Cooperative canary deadline')
            tensor=transform(im).unsqueeze(0)
            with torch.inference_mode():probs,lens=recognizer.forward(tensor)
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
            row=dict(position=position,row_index=record['row_index'],id=record['id'],role='VAL' if kind=='source' else 'SYNTHETIC_VAL_BACKGROUND',kind=kind,raw_path=record['raw_image_path'],raw_sha256=sha(record['raw_image_path']),raw_size=list(image.size),median_value=median,array_path=path.as_posix(),prediction=prediction,strict_decode_error=error,greedy_paths=[[int(a),int(b),int(c),float(d)] for a,b,c,d in decoded],primary=primary,mismatched=mismatched,target_timing=timing,model_updates=0)
            outputs.append(row);dump(R/'case_manifest.json',outputs)
            used=sum(p.stat().st_size for p in R.rglob('*') if p.is_file())
            if used>P['artifact_cap_bytes']:raise RuntimeError('Observed artifact cap')
        print(dict(position=position,row_index=record['row_index'],completed_cases=len(outputs)),flush=True)
    metrics={kind:aggregate([r['primary'] for r in outputs if r['kind']==kind]) for kind in ['source','white','median']};metrics['mismatched_source']=aggregate([r['mismatched'] for r in outputs if r['kind']=='source']);src=metrics['source'];mismatch=metrics['mismatched_source'];predictions={'V1':'PASS' if len(outputs)==15 else 'FAIL','V2':'PASS' if src['raw_CER']<=P['primary_raw_CER_limit'] and src['unreadable']==0 else 'FAIL','V3':'PASS' if mismatch['raw_CER']-src['raw_CER']>=P['mismatch_CER_gap'] else 'FAIL','V4':'PASS' if metrics['white']['valid_empty_decodes']==metrics['median']['valid_empty_decodes']==5 else 'FAIL','V5':'PENDING_INDEPENDENT_AUDIT'}
    original=dict(np.load('results/E426/v1/loaded_parameters.npz',allow_pickle=False));assert all(np.array_equal(v.detach().cpu().numpy(),original[k]) for k,v in model.nn.state_dict().items());dump(R/'endpoint_metrics.json',metrics);dump(R/'canary_summary.json',dict(status='complete_pending_audit',predictions=predictions,source_rows=5,cases=15,raw_targets_preserved=True,NFD_secondary_only=True,upstream_training_overlap='UNKNOWN_ANTICIPATED',not_fresh_generalization=True,no_native_or_FINAL_evaluation=True));status='pass'
except BaseException as e:dump(R/'failure.json',dict(type=type(e).__name__,message=str(e),completed_cases=len(outputs)));raise
finally:dump(R/'producer_summary.json',dict(status=status,body_seconds=time.monotonic()-start,completed_cases=len(outputs),artifact_bytes=sum(p.stat().st_size for p in R.rglob('*') if p.is_file()),model_updates=0,CPU_only_no_requested_GPU_computation=True,no_additional_rows_or_Parquetdecode_or_manual_views_during_prediction=True,no_native_or_FINAL_values=True))
print(dict(status='complete',metrics=metrics,predictions=predictions),flush=True)
