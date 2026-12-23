from pathlib import Path
import sys,time,subprocess,unicodedata
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E428_canary_metrics import score,aggregate,minimum
from tools.E478_context_quantization import quantize
P=load('data/metadata/E478_preregistration.json');verify_bindings(P['bindings'])
L=load('data/metadata/E426_preregistration.json');verify_bindings(L['bindings']);verify_bindings(L['installed_runtime_hashes'])
R=Path('results/E478/v1');R.mkdir(parents=True,exist_ok=False);start=time.monotonic();outputs=[];status='incomplete'
try:
    import numpy as np
    import torch
    from PIL import Image
    from kraken.lib.vgsl import TorchVGSLModel
    from kraken.lib.models import TorchSeqRecognizer
    from kraken.lib.dataset.utils import ImageInputTransforms
    from kraken.lib.codec import PytorchCodec
    from kraken.lib.ctc_decoder import greedy_decoder
    from kraken.lib.exceptions import KrakenEncodeException
    q=subprocess.run([sys.executable,'-m','unittest','tests.test_E478_context_quantization',
                      'tests.test_E428_canary_metrics'],capture_output=True,text=True)
    (R/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8')
    assert q.returncode==0 and 'Ran 10 tests' in q.stderr
    torch.set_num_threads(1);torch.use_deterministic_algorithms(True)
    model=TorchVGSLModel.load_model(Path(L['model']));recognizer=TorchSeqRecognizer(model,device='cpu')
    codec=PytorchCodec(model.codec.c2l,strict=True)
    transform=ImageInputTransforms(1,120,0,1,(16,0),False,False)
    records=load('results/E477/v1/complete_context_ledger.json')
    assert len(records)==47 and load('data/metadata/folio_split.json')['f85_f86']['split']=='train'
    for position,record in enumerate(records):
        with np.load(record['artifact'],allow_pickle=False) as arrays:image=Image.fromarray(quantize(arrays['rgb_float64']))
        gray=image.convert('L');median=int(np.median(np.asarray(gray)))
        label=record['weak_source_token']['literal'];assert type(label) is str and label
        for kind,im in [('source',image),('white',Image.new('L',image.size,255)),('median',Image.new('L',image.size,median))]:
            if time.monotonic()-start>P['maximum_seconds']:raise TimeoutError('Canary worker cooperative deadline')
            tensor=transform(im).unsqueeze(0)
            with torch.inference_mode():probs,lens=recognizer.forward(tensor)
            assert probs.dtype==np.float32 and probs.shape[0]==1 and probs.shape[1]==252 and np.isfinite(probs).all()
            assert np.max(np.abs(probs.sum(1)-1))<=1e-5
            path=R/('case_'+str(position).zfill(2)+'_'+kind+'.npz')
            np.savez_compressed(path,tensor=tensor.detach().cpu().numpy(),probabilities=probs)
            decoded=greedy_decoder(probs[0]);error=None
            try:prediction=''.join(z[0] for z in codec.decode(decoded))
            except KrakenEncodeException as e:prediction=None;error=str(e)
            target=label if kind=='source' else ''
            mismatched=score(records[P['donors'][position]]['weak_source_token']['literal'],prediction) if kind=='source' else None
            timing={}
            if kind=='source':
                for form,text in [('literal',target),('NFD',unicodedata.normalize('NFD',target))]:
                    try:
                        labels=codec.encode(text).tolist();m=minimum(labels)
                        timing[form]=dict(status='FEASIBLE' if probs.shape[2]>=m else 'TIMING_INFEASIBLE',
                                          labels=labels,minimum=m,T=probs.shape[2])
                    except KrakenEncodeException as e:
                        timing[form]=dict(status='UNENCODABLE',error=str(e),labels=None,minimum=None,T=probs.shape[2])
            outputs.append(dict(position=position,source_ordinal=record['plan']['source_ordinal'],
             token_index=record['plan']['token_index'],kind=kind,weak_target=target,
             raw_size=list(image.size),median_value=median,array_path=path.as_posix(),
             prediction=prediction,strict_decode_error=error,
             greedy_paths=[[int(a),int(b),int(c),float(d)] for a,b,c,d in decoded],
             primary=score(target,prediction),mismatched=mismatched,target_timing=timing,
             model_updates=0,physical_label_truth=False))
            dump(R/'case_manifest.json',outputs)
            assert sum(p.stat().st_size for p in R.rglob('*') if p.is_file())<=P['artifact_cap_bytes']
        print(dict(position=position,completed_cases=len(outputs)),flush=True)
    metrics={kind:aggregate([r['primary'] for r in outputs if r['kind']==kind]) for kind in ['source','white','median']}
    metrics['mismatched_source']=aggregate([r['mismatched'] for r in outputs if r['kind']=='source'])
    src=metrics['source'];mismatch=metrics['mismatched_source']
    gates=dict(complete=len(outputs)==141,
       weak_label_agreement=src['raw_CER']<=P['primary_weak_label_CER_limit'] and src['unreadable']==0,
       mismatch_gap=mismatch['raw_CER']-src['raw_CER']>=P['mismatch_CER_gap'],
       blank_controls=metrics['white']['valid_empty_decodes']==metrics['median']['valid_empty_decodes']==47)
    with np.load('results/E426/v1/loaded_parameters.npz',allow_pickle=False) as original:
        assert all(np.array_equal(v.detach().cpu().numpy(),original[k]) for k,v in model.nn.state_dict().items())
    dump(R/'endpoint_metrics.json',metrics)
    dump(R/'canary_summary.json',dict(status='complete_pending_audit',gates=gates,provisional_usefulness=all(gates.values()),
         source_contexts=47,cases=141,model_updates=0,weak_label_truth=False,
         upstream_training_overlap='UNKNOWN',native_translation_or_language=False))
    status='pass_execution'
except BaseException as e:
    dump(R/'failure.json',dict(type=type(e).__name__,message=str(e),completed_cases=len(outputs)));raise
finally:
    dump(R/'producer_summary.json',dict(status=status,body_seconds=time.monotonic()-start,
         completed_cases=len(outputs),artifact_bytes=sum(p.stat().st_size for p in R.rglob('*') if p.is_file()),
         model_updates=0,CPU_only=True,manual_views=0))
print(dict(metrics=metrics,gates=gates),flush=True)
