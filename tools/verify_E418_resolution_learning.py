from pathlib import Path
import sys,os,time,json,math
ROOT=Path.cwd();os.environ.update(CUBLAS_WORKSPACE_CONFIG=':4096:8',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1');sys.path.insert(0,str(ROOT))
import torch,numpy as np
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E402_reader import Reader
from tools.E403_finer_reader import configure
from src.imaging.ctc_numpy import loss_gradient
verify_bindings(load('data/metadata/E418_audit_freeze_v1.json')['bindings']);reg=load('data/metadata/E418_preregistration.json');verify_bindings(reg['bindings']);configure();start=time.perf_counter();R=Path('results/E418/v1');summary=load(R/'summary.json');records=load('results/E417/v1/training_view_records.json');alphabet=load('results/E402/v1/alphabet.json');views=dict(np.load('results/E417/v1/training_views64.npz'));indices=load('results/E401/v1/pilot_row_selection.json')['row_indices'];ledger=load('results/E401/v1/source_role_ledger.json');assert len(records)==32 and [z['row_index'] for z in records]==indices and all(ledger[i]['role']=='TRAIN' for i in indices)
targets=[z['target_labels'] for z in records];widths=[z['T'] for z in records];minimum=lambda t:len(t)+sum(t[j]==t[j-1] for j in range(1,len(t)))
valid=[]
for offset in range(1,32):
    donors=[(i+offset)%32 for i in range(32)]
    if all(targets[i]!=targets[j] and widths[i]>=minimum(targets[j]) for i,j in enumerate(donors)):valid.append(dict(offset=offset,donors=donors))
assert valid;donor=load(R/'donor_plan.json')['plan'];assert donor==valid[0];assert sorted(donor['donors'])==list(range(32));assert sorted(tuple(targets[j]) for j in donor['donors'])==sorted(tuple(t) for t in targets)
rng=np.random.default_rng(405001);orders=[rng.permutation(32).tolist() for _ in range(80)];assert load(R/'epoch_orders.json')==orders
counts=dict(paired=0,mispaired=0);trace=[]
with (R/'updates.jsonl').open(encoding='utf8') as f:
    for epoch,order in enumerate(orders,1):
        sums={a:dict(source=0.,white=0.) for a in counts}
        for i in order:
            for arm in ['paired','mispaired']:
                assigned=i if arm=='paired' else donor['donors'][i]
                for kind in ['source','white']:
                    z=json.loads(next(f));counts[arm]+=1
                    assert {k:z[k] for k in ['epoch','position','row_index','arm','kind','assigned_position','step']}==dict(epoch=epoch,position=i,row_index=indices[i],arm=arm,kind=kind,assigned_position=assigned if kind=='source' else None,step=counts[arm])
                    assert math.isfinite(z['loss']) and z['loss']>=0 and math.isfinite(z['preclip_gradient_norm']) and z['preclip_gradient_norm']>0;sums[arm][kind]+=z['loss']
        trace.append(dict(epoch=epoch,updates_per_arm=dict(counts),mean_loss={a:{k:v/32 for k,v in s.items()} for a,s in sums.items()}))
    assert f.read()==''
assert counts==dict(paired=5120,mispaired=5120)
for a,b in zip(trace,load(R/'epoch_trace.json')):assert all(a[k]==b[k] for k in a)
cps=load(R/'checkpoint_manifest.json');assert len(cps)==17 and [z['epoch'] for z in cps]==list(range(0,81,5));models={a:Reader(len(alphabet)).cuda() for a in counts};loaded={}
for z in cps:
    assert sha(z['path'])==z['sha256'];cp=torch.load(z['path'],map_location='cpu',weights_only=True);e=z['epoch'];expected={a:e*64 for a in counts};assert cp['counts']==z['counts']==expected and cp['epoch']==e and cp['alphabet']==alphabet and cp['donors']==donor
    for arm in counts:
        assert all(torch.isfinite(v).all() for v in cp['models'][arm].values());states=cp['optimizers'][arm]['state'];assert len(states)==(0 if e==0 else len(cp['models'][arm]))
        for state in states.values():
            assert float(state['step'])==e*64 and all(torch.isfinite(state[k]).all() for k in ['exp_avg','exp_avg_sq'])
    if e in [0,80]:loaded[e]=cp
assert all(torch.equal(v,loaded[0]['models']['mispaired'][k]) for k,v in loaded[0]['models']['paired'].items())
torch.manual_seed(405001);fresh=Reader(len(alphabet));assert all(torch.equal(v,loaded[0]['models']['paired'][k]) for k,v in fresh.state_dict().items());assert sum(p.numel() for p in fresh.parameters())==79924

def decode(a):
    labels=np.argmax(a,axis=1).tolist();result=[];previous=None
    for k in labels:
        if k and k!=previous:result.append(alphabet[k])
        previous=k
    return result

def distance(a,b):
    table=np.zeros((len(a)+1,len(b)+1),dtype=np.int32);table[:,0]=np.arange(len(a)+1);table[0,:]=np.arange(len(b)+1)
    for i in range(1,len(a)+1):
        for j in range(1,len(b)+1):table[i,j]=min(table[i-1,j]+1,table[i,j-1]+1,table[i-1,j-1]+(a[i-1]!=b[j-1]))
    return int(table[-1,-1])

metrics={};max_ctc=0.;max_logit=0.;cases=0
for stage,e in [('initial',0),('endpoint',80)]:
    saved=dict(np.load(R/(stage+'_logits.npz')));rows=load(R/(stage+'_outputs.json'));assert len(rows)==192 and len(saved)==192;position=0;met={}
    for arm,m in models.items():
        m.load_state_dict(loaded[e]['models'][arm]);m.eval();met[arm]={}
        for kind in ['source','white','median']:
            aggregate=dict(lines=32,target_codepoints=0,edit_errors=0,CER=None,exact_lines=0,empty_decodes=0,predicted_codepoints=0,assigned_target_CER=None);assigned_count=0;assigned_errors=0
            for i,record in enumerate(records):
                view=views['row_'+str(record['row_index'])];x=1-view.astype(np.float32)/255
                if kind=='white':x=np.zeros_like(x)
                if kind=='median':x=np.full_like(x,np.float32(1-float(np.median(view))/255))
                with torch.no_grad():actual=m(torch.tensor(x[None,None,:,:],device='cuda'))[:,0,:].double().cpu().numpy()
                key=arm+'_'+kind+'_row_'+str(record['row_index']);a=saved[key];delta=float(np.max(np.abs(actual-a)));max_logit=max(max_logit,delta);assert delta==0 and a.shape==(widths[i],len(alphabet));assert np.isfinite(a).all()
                r=rows[position];position+=1;target=record['target_codepoints'] if kind=='source' else [];pred=decode(a);assigned=records[donor['donors'][i]]['target_codepoints'] if arm=='mispaired' and kind=='source' else target;err=distance(target,pred);aerr=distance(assigned,pred)
                assert r==dict(arm=arm,kind=kind,position=i,row_index=indices[i],role='TRAIN' if kind=='source' else 'SYNTHETIC_TRAIN_BACKGROUND',target_codepoints=target,predicted_codepoints=pred,edit_errors=err,target_length=len(target),assigned_target_errors=aerr,assigned_target_length=len(assigned),exact=pred==target,CTC_loss_per_target=r['CTC_loss_per_target'])
                if kind=='source':
                    cost=loss_gradient(a,record['target_labels'])[0]/len(record['target_labels']);delta=abs(cost-r['CTC_loss_per_target']);max_ctc=max(max_ctc,delta);assert delta<=1e-6
                else:assert r['CTC_loss_per_target'] is None
                aggregate['target_codepoints']+=len(target);aggregate['edit_errors']+=err;aggregate['exact_lines']+=int(pred==target);aggregate['empty_decodes']+=int(not pred);aggregate['predicted_codepoints']+=len(pred);assigned_count+=len(assigned);assigned_errors+=aerr;cases+=1
                assert time.perf_counter()-start<600
            aggregate['CER']=aggregate['edit_errors']/aggregate['target_codepoints'] if aggregate['target_codepoints'] else None;aggregate['assigned_target_CER']=assigned_errors/assigned_count if assigned_count else None;met[arm][kind]=aggregate
    assert met==load(R/(stage+'_metrics.json'))==summary[stage];metrics[stage]=met
p=metrics['endpoint']['paired'];q=metrics['endpoint']['mispaired'];predictions=dict(P1='PASS',P2='PASS' if p['source']['CER']<=.60 else 'FAIL',P3='PASS' if q['source']['CER']-p['source']['CER']>=.20 else 'FAIL',P4='PASS' if p['white']['empty_decodes']==p['median']['empty_decodes']==32 else 'FAIL',P5='PASS');assert predictions==summary['predictions'];assert summary['joint_TRAIN_readiness']==all(v=='PASS' for v in predictions.values())
dump(R/'independent_validation.json',dict(status='pass',draws_checked=10240,checkpoints_hashed_and_structural_optimizer_steps_checked=17,exact_initialization_and_GPU_logit_replay_cases=cases,maximum_logit_difference=max_logit,maximum_independent_NumPy_CTC_per_target_difference=max_ctc,metrics=metrics,predictions=predictions,joint_TRAIN_readiness=summary['joint_TRAIN_readiness'],all32_TRAIN_unchanged_no_new_codec_or_protected_or_native_values=True,full_10240_gradient_and_optimizer_trajectory_not_replayed=True,seconds=time.perf_counter()-start));print(load(R/'independent_validation.json'))
