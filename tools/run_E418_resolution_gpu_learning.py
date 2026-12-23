from pathlib import Path
from datetime import datetime,timezone
import sys,os,time,json,unittest
ROOT=Path.cwd();os.environ.update(CUBLAS_WORKSPACE_CONFIG=':4096:8',TORCH_HOME=str(ROOT/'cache/torch260_home'),CUDA_CACHE_PATH=str(ROOT/'cache/cuda_torch260'),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1');sys.path.insert(0,str(ROOT))
import torch,numpy as np
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E402_reader import Reader
from tools.E403_finer_reader import configure
from tools.E404_cpu64_loss import ctc64
from tools.E405_controlled_learning import rotation_donors,minimum,median_constant
from tools.E417_resolution_geometry import pixels64 as pixels
from src.imaging.ctc_numpy import greedy_decode,edit_distance
reg=load('data/metadata/E418_preregistration.json');verify_bindings(reg['bindings']);assert torch.__version__=='2.6.0+cu124' and torch.cuda.is_available();configure();start=time.perf_counter();R=Path('results/E418/v1');assert not R.exists();R.mkdir(parents=True);(R/'checkpoints').mkdir()
tests=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromNames(['tests.test_E405_controlled_learning','tests.test_E417_resolution_reader']));assert tests.wasSuccessful() and tests.testsRun==13;torch.manual_seed(405001)
records=load('results/E417/v1/training_view_records.json');alphabet=load('results/E402/v1/alphabet.json');views=dict(np.load('results/E417/v1/training_views64.npz'));indices=load('results/E401/v1/pilot_row_selection.json')['row_indices'];ledger=load('results/E401/v1/source_role_ledger.json');assert len(records)==32 and [z['row_index'] for z in records]==indices and all(ledger[i]['role']=='TRAIN' for i in indices)
targets=[z['target_labels'] for z in records];times=[z['T'] for z in records];assert all(len(t)>0 and T>=minimum(t) for t,T in zip(targets,times));donor=rotation_donors(targets,times)
dump(R/'donor_plan.json',dict(plan=donor,nominal_rows=32,all_source_targets_views_and_roles_unchanged=True,old_E402_readiness_statuses_retained=True,computed_before_updates=True))
if donor is None:dump(R/'not_ready.json',dict(reason='no feasible first cyclic derangement',updates=0));sys.exit(2)
orders=[np.random.default_rng(405001).permutation(32).tolist()]
rng=np.random.default_rng(405001);orders=[rng.permutation(32).tolist() for _ in range(80)];dump(R/'epoch_orders.json',orders)
data=[torch.tensor(pixels(views['row_'+str(z['row_index'])]),device='cuda') for z in records];blank=[torch.zeros_like(x) for x in data];median=[torch.full_like(x,median_constant(views['row_'+str(z['row_index'])])) for x,z in zip(data,records)]
torch.manual_seed(405001);base=Reader(len(alphabet));state={k:v.clone() for k,v in base.state_dict().items()};models={arm:Reader(len(alphabet)).cuda() for arm in ['paired','mispaired']}
for m in models.values():m.load_state_dict(state)
baseline=torch.load('results/E405/v1/checkpoints/epoch_000.pt',map_location='cpu',weights_only=True);assert all(torch.equal(v,baseline['models']['paired'][k]) for k,v in state.items())
opts={arm:torch.optim.Adam(m.parameters(),lr=.001,betas=(.9,.999),eps=1e-8,weight_decay=0,foreach=False,fused=False,amsgrad=False) for arm,m in models.items()};assert all(torch.equal(v,models['mispaired'].state_dict()[k]) for k,v in models['paired'].state_dict().items());counts={arm:0 for arm in models};checkpoints=[]
def cpu_tree(value):
    if isinstance(value,torch.Tensor):return value.detach().cpu().clone()
    if isinstance(value,dict):return {k:cpu_tree(v) for k,v in value.items()}
    if isinstance(value,list):return [cpu_tree(v) for v in value]
    if isinstance(value,tuple):return tuple(cpu_tree(v) for v in value)
    return value
def checkpoint(epoch,label=None):
    p=R/'checkpoints'/('epoch_'+str(epoch).zfill(3)+(('_'+label) if label else '')+'.pt');assert not p.exists();torch.save(dict(epoch=epoch,counts=dict(counts),models={a:cpu_tree(m.state_dict()) for a,m in models.items()},optimizers={a:cpu_tree(o.state_dict()) for a,o in opts.items()},alphabet=alphabet,donors=donor),p);z=dict(epoch=epoch,path=p.as_posix(),sha256=sha(p),counts=dict(counts));checkpoints.append(z);dump(R/'checkpoint_manifest.json',checkpoints);return z
def score(stage):
    outputs=[];emissions={}
    with torch.no_grad():
        for arm,m in models.items():
            m.eval()
            for kind,inputs in [('source',data),('white',blank),('median',median)]:
                for i,(z,x) in enumerate(zip(records,inputs)):
                    logits=m(x);a=logits[:,0,:].double().cpu().numpy();pred=greedy_decode(a);cp=[alphabet[k] for k in pred];target=z['target_codepoints'] if kind=='source' else [];assigned=records[donor['donors'][i]]['target_codepoints'] if arm=='mispaired' and kind=='source' else target
                    outputs.append(dict(arm=arm,kind=kind,position=i,row_index=z['row_index'],role='TRAIN' if kind=='source' else 'SYNTHETIC_TRAIN_BACKGROUND',target_codepoints=target,predicted_codepoints=cp,edit_errors=edit_distance(target,cp),target_length=len(target),assigned_target_errors=edit_distance(assigned,cp),assigned_target_length=len(assigned),exact=cp==target,CTC_loss_per_target=float(ctc64(logits,targets[i])) if kind=='source' else None));emissions[arm+'_'+kind+'_row_'+str(z['row_index'])]=a
    dump(R/(stage+'_outputs.json'),outputs);np.savez_compressed(R/(stage+'_logits.npz'),**emissions);return outputs
def metrics(out):
    result={}
    for arm in models:
        result[arm]={}
        for kind in ['source','white','median']:
            a=[z for z in out if z['arm']==arm and z['kind']==kind];n=sum(z['target_length'] for z in a);e=sum(z['edit_errors'] for z in a);assigned=sum(z['assigned_target_length'] for z in a);result[arm][kind]=dict(lines=len(a),target_codepoints=n,edit_errors=e,CER=e/n if n else None,exact_lines=sum(z['exact'] for z in a),empty_decodes=sum(not z['predicted_codepoints'] for z in a),predicted_codepoints=sum(len(z['predicted_codepoints']) for z in a),assigned_target_CER=sum(z['assigned_target_errors'] for z in a)/assigned if assigned else None)
    return result
checkpoint(0);initial=score('initial');dump(R/'initial_metrics.json',metrics(initial));trace=[];completed=0;updates=0;torch.cuda.reset_peak_memory_stats()
with (R/'updates.jsonl').open('x',encoding='utf8') as log:
    for epoch,order in enumerate(orders,1):
        losses={a:dict(source=0.,white=0.) for a in models}
        for position in order:
            for arm,m in models.items():
                m.train();assigned=position if arm=='paired' else donor['donors'][position]
                for kind,x,target in [('source',data[position],targets[assigned]),('white',blank[position],[])]:
                    opt=opts[arm];opt.zero_grad(set_to_none=True);logits=m(x);cost=ctc64(logits,target)
                    if not target:cost=cost*4/len(logits)
                    cost.backward();norm=torch.nn.utils.clip_grad_norm_(m.parameters(),5);assert torch.isfinite(cost) and torch.isfinite(norm) and float(norm)>0;opt.step();counts[arm]+=1;updates+=1;losses[arm][kind]+=float(cost.detach());log.write(json.dumps(dict(epoch=epoch,position=position,row_index=records[position]['row_index'],arm=arm,kind=kind,assigned_position=assigned if target else None,step=counts[arm],loss=float(cost.detach()),preclip_gradient_norm=float(norm)),separators=(',',':'))+'\n')
                    if time.perf_counter()-start>2400:
                        log.flush();cp=checkpoint(epoch,'incomplete');dump(R/'incomplete.json',dict(reason='fixed2400secondcap',completed_epochs=completed,partial_epoch=epoch,updates=updates,checkpoint=cp,endpoint_not_evaluated=True));sys.exit(2)
        completed=epoch;log.flush();z=dict(epoch=epoch,updates_per_arm=dict(counts),mean_loss={a:{k:v/32 for k,v in loss.items()} for a,loss in losses.items()},seconds=time.perf_counter()-start);trace.append(z);dump(R/'epoch_trace.json',trace);dump(R/'progress.json',z)
        if epoch%5==0:checkpoint(epoch);print(z,flush=True)
endpoint=score('endpoint');met=metrics(endpoint);dump(R/'endpoint_metrics.json',met);p=met['paired'];q=met['mispaired'];pred=dict(P1='PASS' if updates==10240 and all(v==5120 for v in counts.values()) else 'FAIL',P2='PASS' if p['source']['CER']<=.60 else 'FAIL',P3='PASS' if q['source']['CER']-p['source']['CER']>=.20 else 'FAIL',P4='PASS' if p['white']['empty_decodes']==p['median']['empty_decodes']==32 else 'FAIL',P5='PASS')
dump(R/'summary.json',dict(status='complete_pending_independent_validation',epochs=80,total_updates=updates,updates_per_arm=counts,nominal_TRAIN_rows=32,donor_rotation=donor['offset'],initial=metrics(initial),endpoint=met,predictions=pred,joint_TRAIN_readiness=all(v=='PASS' for v in pred.values()),protected_evaluation_not_run=True,no_native_or_translation_claim=True,torch_version=torch.__version__,python_version=sys.version,numpy_version=np.__version__,device=torch.cuda.get_device_name(0),CUDA_peak_allocated_bytes=torch.cuda.max_memory_allocated(),CUDA_peak_reserved_bytes=torch.cuda.max_memory_reserved(),whole_device_peak_not_measured=True,artifact_bytes=sum(p.stat().st_size for p in R.rglob('*') if p.is_file()),seconds=time.perf_counter()-start));print(load(R/'summary.json'),flush=True)
