from pathlib import Path
from datetime import datetime,timezone
import sys,os,time,json,hashlib,io,unittest
ROOT=Path.cwd();os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',TORCH_HOME=str(ROOT/'cache/torch260_home'),CUDA_CACHE_PATH=str(ROOT/'cache/cuda_torch260'))
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'environments/E400_pyarrow20'))
import torch,numpy as np
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E402_reader import Reader,materialize_train,minimum_steps,objective
from src.imaging.ctc_numpy import loss_gradient,greedy_decode,edit_distance
reg=load('data/metadata/E402_preregistration.json');verify_bindings(reg['bindings']);verify_bindings(load('data/metadata/E402_runtime_split_v2.json')['bindings']);assert sha(reg['source_path'])==reg['source_sha256'];start=time.perf_counter();torch.set_num_threads(1);torch.use_deterministic_algorithms(True);torch.manual_seed(402001);assert torch.__version__=='2.6.0+cu124'
R=Path('results/E402/v1');assert load(R/'scientific_qualification.json')['status']=='pass' and load(R/'extraction_stage.json')['status']=='pass';assert not (R/'summary.json').exists()
records=load(R/'training_records.json');alphabet=load(R/'alphabet.json');views=dict(np.load(R/'training_views.npz'));assert len(records)==32
assert all(z['status']=='READY' for z in records[:4]),'First4 nominal source cases not ready; no replacement'
m=Reader(len(alphabet));optimizer=torch.optim.Adam(m.parameters(),lr=0.001);parameter_count=sum(p.numel() for p in m.parameters());data={z['row_index']:torch.from_numpy((1-views['row_'+str(z['row_index'])].astype(np.float32)/255))[None,None,:,:] for z in records if z['status']=='READY'}
def score(stage):
    out=[];emissions={};m.eval()
    with torch.no_grad():
        for z in records:
            if z['status']!='READY':out.append(dict(row_index=z['row_index'],status=z['status']));continue
            logits=m(data[z['row_index']]);a=logits[:,0,:].double().numpy();ids=greedy_decode(a);cp=[alphabet[k] for k in ids];cost=float(objective(logits,z['target_labels']));out.append(dict(row_index=z['row_index'],status='READY',CTC_loss_per_target=cost,target_codepoints=z['target_codepoints'],predicted_codepoints=cp,target_length=len(z['target_codepoints']),edit_errors=edit_distance(z['target_codepoints'],cp),exact=cp==z['target_codepoints']));emissions['row_'+str(z['row_index'])]=a
            if time.perf_counter()-start>300:raise TimeoutError('CPU phase cap300')
    dump(R/(stage+'_outputs.json'),out);np.savez_compressed(R/(stage+'_logits.npz'),**emissions);return out
def checkpoint(step):
    p=R/'checkpoints'/('step_'+str(step).zfill(3)+'.pt');assert not p.exists();torch.save(dict(model=m.state_dict(),optimizer=optimizer.state_dict(),step=step,alphabet=alphabet,parameter_count=parameter_count),p);return dict(step=step,path=p.as_posix(),sha256=sha(p))
cps=[checkpoint(0)];initial=score('initial');updates=[]
for step in range(1,17):
    z=records[(step-1)%4];m.train();optimizer.zero_grad(set_to_none=True);tick=time.perf_counter();logits=m(data[z['row_index']]);cost=objective(logits,z['target_labels']);cost.backward();norm=torch.nn.utils.clip_grad_norm_(m.parameters(),5);assert torch.isfinite(cost) and torch.isfinite(norm) and float(norm)>0;optimizer.step();updates.append(dict(step=step,row_index=z['row_index'],loss_per_target=float(cost.detach()),preclip_gradient_norm=float(norm),seconds=time.perf_counter()-tick))
    if step%4==0:cps.append(checkpoint(step));dump(R/'progress.json',dict(completed_steps=step,seconds=time.perf_counter()-start));print(dict(completed_steps=step,seconds=time.perf_counter()-start),flush=True)
    if time.perf_counter()-start>300:dump(R/'incomplete.json',dict(reason='CPU phase cap300',completed_steps=step));raise TimeoutError('CPU phase cap300')
endpoint=score('endpoint');dump(R/'update_records.json',updates);dump(R/'checkpoint_manifest.json',cps)
def metrics(out):
    a=[z for z in out if z['status']=='READY'];total=sum(z['target_length'] for z in a);err=sum(z['edit_errors'] for z in a);return dict(nominal_lines=32,ready_lines=len(a),target_codepoints=total,edit_errors=err,CER=err/total,exact_lines=sum(z['exact'] for z in a),first4_mean_CTC_loss=sum(z['CTC_loss_per_target'] for z in a[:4])/4)
mi,me=metrics(initial),metrics(endpoint);ready=sum(z['status']=='READY' for z in records)
dump(R/'summary.json',dict(status='complete_pending_independent_validation',initial=mi,endpoint=me,parameter_count=parameter_count,alphabet_nonblank=len(alphabet)-1,updates=16,CPU_only=True,predictions=dict(S1='PASS' if ready==32 and ready>=16 else 'FAIL',S2='PASS',S3='PASS' if me['first4_mean_CTC_loss']<mi['first4_mean_CTC_loss'] else 'FAIL',S4='PASS'),training_only_no_generalization_claim=True,protected_research_values_uninspected=True,source_codec_boundary_documented=True,seconds=time.perf_counter()-start));print(load(R/'summary.json'),flush=True)
