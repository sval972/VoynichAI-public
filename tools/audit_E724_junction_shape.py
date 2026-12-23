"""Independent forward diagonal shortest paths/counts/lexical witnesses."""
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
from itertools import product
import sys,gzip,json,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings

def forward(source,target,chars,gaps,cap=250000):
    n,m=len(source),len(target);cells=(n+1)*(m+1)
    if cells>cap:return 'CENSORED',None,None,None
    d={(0,0):0};ways={(0,0):1};trace={(0,0):()}
    for diagonal in range(n+m+1):
        for i in range(max(0,diagonal-m),min(n,diagonal)+1):
            j=diagonal-i
            if (i,j) not in d:continue
            edges=[]
            if i<n and j<m:
                if source[i]==target[j]:edges.append((0,i+1,j+1,0))
                elif i in chars:edges.append((1,i+1,j+1,1))
            if i<n and i in chars:edges.append((2,i+1,j,1))
            if j<m and i in gaps:edges.append((3,i,j+1,1))
            for rank,a,b,cost in edges:
                key=(a,b);value=d[i,j]+cost;candidate=trace[i,j]+(rank,)
                if key not in d or value<d[key]:d[key]=value;ways[key]=ways[i,j];trace[key]=candidate
                elif value==d[key]:ways[key]+=ways[i,j];trace[key]=min(trace[key],candidate)
    if (n,m) not in d:return 'INCOMPATIBLE',None,0,None
    return 'COMPLETE',d[n,m],ways[n,m],trace[n,m]

def mask(components,name):
    n=len(''.join(components));internal=[sum(map(len,components[:i])) for i in range(1,len(components))]
    if name=='ID':chars=[];gaps=[]
    elif name=='UNRESTRICTED':chars=list(range(n));gaps=list(range(n+1))
    else:
        cuts=[]
        if name.startswith(('I','B')):cuts.extend(internal)
        if name.startswith(('E','B')):cuts.extend([0,n])
        radius=int(name[-1]);chars=[i for i in range(n) if any(k-radius<=i<k+radius for k in cuts)];gaps=[i for i in range(n+1) if any(abs(i-k)<=radius for k in cuts)]
    return dict(character_indices=chars,insertion_gaps=gaps,internal_cuts=internal,input_characters=n,editable_characters=len(chars),protected_characters=n-len(chars),fully_editable_source=len(chars)==n,universal_output_support=len(chars)==n and len(gaps)>0)

def witness(source,target,path,chars,gaps):
    result=[];i=j=0
    for rank in path:
        if rank==0:assert source[i]==target[j];op='MATCH';a,b,cost=i+1,j+1,0
        elif rank==1:assert i in chars and source[i]!=target[j];op='SUBSTITUTE';a,b,cost=i+1,j+1,1
        elif rank==2:assert i in chars;op='DELETE';a,b,cost=i+1,j,1
        else:assert rank==3 and i in gaps;op='INSERT';a,b,cost=i,j+1,1
        result.append(dict(operation=op,input_index=i,output_index=j,source=source[i] if a>i else None,target=target[j] if b>j else None,cost=cost));i,j=a,b
    assert (i,j)==(len(source),len(target));return result

def main():
    start=time.perf_counter();out=Path('results/E724/v1');reg=load('data/metadata/E724_preregistration.json')
    for n in ('preregistration','code_freeze','output_freeze','audit_code_freeze'):verify_bindings(load('data/metadata/E724_'+n+'.json')['bindings'])
    with gzip.open(out/'exhaustive_qualification.jsonl.gz','rt',encoding='utf8') as f:fixtures=[json.loads(line) for line in f]
    strings=[''.join(x) for n in range(4) for x in product('ab',repeat=n)];expected_keys={(s,t,cm,gm) for s in strings for t in strings for cm in range(1<<len(s)) for gm in range(1<<(len(s)+1))}
    assert len(fixtures)==len(expected_keys)==17550 and {(x['source'],x['target'],x['character_mask'],x['gap_mask']) for x in fixtures}==expected_keys
    for q in fixtures:
        n=len(q['source']);chars={i for i in range(n) if q['character_mask']>>i&1};gaps={i for i in range(n+1) if q['gap_mask']>>i&1}
        status,cost,count,path=forward(q['source'],q['target'],chars,gaps);assert cost==q['minimum_cost'] and str(count)==q['minimum_path_count']
    with gzip.open('results/E723/v1/outer_token_pairs.jsonl.gz','rt',encoding='utf8') as f:sourcepairs=[json.loads(line) for line in f]
    with gzip.open(out/'pair_alignments.jsonl.gz','rt',encoding='utf8') as f:records=[json.loads(line) for line in f]
    assert len(sourcepairs)==len(records)==2743;questions=0;steps=0;finite=0
    models=['ID','I1','I2','E1','E2','B1','B2','UNRESTRICTED']
    for index,(p,r) in enumerate(zip(sourcepairs,records)):
        assert p['role']=='PRIOR_TRAIN' and all(r[k]==p[k] for k in ('pair_id','case','block_ordinal','group_id','surface_kind','source_layer_agreement'))
        assert r['pair_class']==p['status'] and list(r['models'])==models
        if not p['complete_child_unsandhied']:
            assert r['input'] is None and r['input_components'] is None and r['nonidentical'] is None and r['target']==p['parent_FORM']
            assert r['models']=={k:dict(status='NOT_EVALUABLE') for k in models};questions+=8;continue
        source=''.join(p['child_unsandhied_values']);target=p['parent_FORM'];assert r['input_components']==p['child_unsandhied_values'] and r['input']==source and r['target']==target and r['nonidentical']==(source!=target)
        base_status,base_cost,base_count,base_path=forward(source,target,set(range(len(source))),set(range(len(source)+1)),reg['max_cells_per_pair_model'])
        for name in models:
            got=r['models'][name];ma=mask(r['input_components'],name);assert got['mask']==ma
            chars=set(ma['character_indices']);gaps=set(ma['insertion_gaps']);status,cost,count,path=forward(source,target,chars,gaps,reg['max_cells_per_pair_model']);questions+=1
            assert got['status']==status and got['cells']==(len(source)+1)*(len(target)+1) and got['minimum_cost']==cost
            assert got['minimum_path_count']==(None if count is None else str(count))
            if status=='COMPLETE':
                w=witness(source,target,path,chars,gaps);assert got['witness']==w and sum(e['cost'] for e in w)==cost;steps+=len(w);finite+=1;atmin=cost==base_cost
            else:assert got['witness'] is None;atmin=None if status=='CENSORED' else False
            assert got['at_global_minimum']==atmin and got['nonidentical_protected_core_global_fit']==bool(source!=target and ma['protected_characters']>0 and atmin)
        if index%512==0:print('audited',index+1,'pairs',flush=True)
        assert time.perf_counter()-start<reg['phase_seconds']
    summary=load(out/'summary.json');assert summary['pairs']==2743 and summary['models']==models
    for cls,table in summary['classes'].items():
        rr=[r for r in records if r['pair_class']==cls]
        for name in models:
            mm=[r['models'][name] for r in rr];ff=[m for m in mm if m['status']=='COMPLETE']
            expected=dict(pairs=len(rr),statuses=dict(Counter(m['status'] for m in mm)),global_min_attained=sum(m.get('at_global_minimum') is True for m in mm),finite_higher_cost=sum(m['status']=='COMPLETE' and m.get('at_global_minimum') is False for m in mm),ambiguous_minimum_paths=sum(int(m['minimum_path_count'])>1 for m in ff),universal_output_support=sum(m.get('mask',{}).get('universal_output_support',False) for m in mm),nonidentical_protected_core_global_fits=sum(m.get('nonidentical_protected_core_global_fit',False) for m in mm))
            assert table[name]==expected
    failures=[r['pair_id'] for r in records if r['pair_class']=='COMPLETE_UNFLAGGED' and (r['models']['B2']['status']=='INCOMPATIBLE' or r['models']['B2']['status']=='COMPLETE' and not r['models']['B2']['at_global_minimum'])]
    censored=[r['pair_id'] for r in records if r['pair_class']=='COMPLETE_UNFLAGGED' and r['models']['B2']['status']=='CENSORED']
    assert failures==summary['HJ2_failure_pair_ids']==[] and censored==summary['HJ2_censored_pair_ids']==[] and summary['HJ2']=='SUPPORTED_ON_FIXED_PAIRS'
    assert summary['classes']['COMPLETE_UNFLAGGED']['B2']['global_min_attained']==356
    assert summary['nonidentical_unflagged_protected_core_B2_exists']==any(r['pair_class']=='COMPLETE_UNFLAGGED' and r['models']['B2'].get('nonidentical_protected_core_global_fit',False) for r in records)
    examples=load(out/'first_B2_failure_examples.json')
    for cls,ee in examples.items():assert ee==[r for r in records if r['pair_class']==cls and (r['models']['B2']['status']=='INCOMPATIBLE' or r['models']['B2']['status']=='COMPLETE' and not r['models']['B2']['at_global_minimum'])][:5]
    receipt=load(out/'run_receipt.json');assert receipt['fixtures']==16 and receipt['brute_questions']==17550 and receipt['model_questions']==questions==21944
    assert not any(r['models'][name]['status']=='CENSORED' for r in records for name in models)
    dump(out/'independent_audit.json',dict(all_complete=True,utc=datetime.now(timezone.utc).isoformat(),fixtures=16,exhaustive_questions=17550,natural_pair_model_questions=questions,finite_alignment_witnesses=finite,witness_operations_checked=steps,source_pairs=2743,HJ2='SUPPORTED_ON_FIXED_PAIRS',unflagged_B2_global_min_pairs=356,flagged_B2_incompatible_pairs=summary['classes']['COMPLETE_RECONSTRUCTION_KEY_PRESENT']['B2']['statuses']['INCOMPATIBLE'],no_censors=True,every_mask_cost_exact_count_and_lexical_witness_replayed=True,seconds=time.perf_counter()-start,limits='Independent forward shortest paths/counts/witnesses and complete masks/summary replay. Supplied component boundaries and provider annotations remain oracle inputs; no native, phonological grammar, historical causality or key recovery.'))
    print(load(out/'independent_audit.json'))
if __name__=='__main__':main()
