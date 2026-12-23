"""Exact codepoint edit paths with fixed original-input character/gap masks."""

MODELS=('ID','I1','I2','E1','E2','B1','B2','UNRESTRICTED')
def masks(components,model):
    if model not in MODELS:raise ValueError('Unknown frozen model')
    if not components or any(type(x) is not str or not x for x in components):raise ValueError('Nonempty literal components required')
    n=sum(map(len,components));cuts=[];position=0
    for word in components[:-1]:position+=len(word);cuts.append(position)
    if model=='ID':chars=set();gaps=set()
    elif model=='UNRESTRICTED':chars=set(range(n));gaps=set(range(n+1))
    else:
        radius=int(model[1]);selected=(cuts if model[0] in ('I','B') else [])+([0,n] if model[0] in ('E','B') else [])
        chars={i for k in selected for i in range(max(0,k-radius),min(n,k+radius))}
        gaps={i for k in selected for i in range(max(0,k-radius),min(n,k+radius)+1)}
    return dict(character_indices=sorted(chars),insertion_gaps=sorted(gaps),internal_cuts=cuts,
        input_characters=n,editable_characters=len(chars),protected_characters=n-len(chars),fully_editable_source=len(chars)==n,
        universal_output_support=len(chars)==n and bool(gaps))

def align_masked(source,target,editable_characters,insertion_gaps,max_cells=250000):
    if type(source) is not str or type(target) is not str:raise ValueError('Literal strings required')
    n,m=len(source),len(target);chars=set(editable_characters);gaps=set(insertion_gaps)
    if any(type(i) is not int or not 0<=i<n for i in chars) or any(type(i) is not int or not 0<=i<=n for i in gaps):raise ValueError('Invalid original input coordinates')
    if type(max_cells) is not int or max_cells<1:raise ValueError('Positive cell cap required')
    cells=(n+1)*(m+1)
    if cells>max_cells:return dict(status='CENSORED',cells=cells,minimum_cost=None,minimum_path_count=None,witness=None)
    def edges(i,j):
        out=[]
        if i<n and j<m:
            if source[i]==target[j]:out.append(('MATCH',i+1,j+1,0))
            elif i in chars:out.append(('SUBSTITUTE',i+1,j+1,1))
        if i<n and i in chars:out.append(('DELETE',i+1,j,1))
        if j<m and i in gaps:out.append(('INSERT',i,j+1,1))
        return out
    distance=[[None]*(m+1) for _ in range(n+1)];count=[[0]*(m+1) for _ in range(n+1)]
    distance[n][m]=0;count[n][m]=1
    for i in range(n,-1,-1):
        for j in range(m,-1,-1):
            if i==n and j==m:continue
            best=None;ways=0
            for op,a,b,cost in edges(i,j):
                suffix=distance[a][b]
                if suffix is None:continue
                value=cost+suffix
                if best is None or value<best:best=value;ways=count[a][b]
                elif value==best:ways+=count[a][b]
            distance[i][j]=best;count[i][j]=ways
    if distance[0][0] is None:return dict(status='INCOMPATIBLE',cells=cells,minimum_cost=None,minimum_path_count='0',witness=None)
    witness=[];i=j=0
    while i<n or j<m:
        choices=[e for e in edges(i,j) if distance[e[1]][e[2]] is not None and e[3]+distance[e[1]][e[2]]==distance[i][j]]
        assert choices
        op,a,b,cost=choices[0]
        witness.append(dict(operation=op,input_index=i,output_index=j,source=source[i] if a>i else None,target=target[j] if b>j else None,cost=cost));i,j=a,b
    return dict(status='COMPLETE',cells=cells,minimum_cost=distance[0][0],minimum_path_count=str(count[0][0]),witness=witness)

def evaluate_pair(pair,max_cells=250000):
    if pair['role']!='PRIOR_TRAIN':raise ValueError('Protected source')
    base={k:pair[k] for k in ('pair_id','case','block_ordinal','group_id','surface_kind','source_layer_agreement')}
    base['pair_class']=pair['status'];base['models']={}
    if not pair['complete_child_unsandhied']:
        base.update(input_components=None,input=None,target=pair['parent_FORM'],nonidentical=None)
        base['models']={name:dict(status='NOT_EVALUABLE') for name in MODELS};return base
    components=pair['child_unsandhied_values'];source=''.join(components);target=pair['parent_FORM'];base.update(input_components=components,input=source,target=target,nonidentical=source!=target)
    unrestricted_mask=masks(components,'UNRESTRICTED');baseline=align_masked(source,target,unrestricted_mask['character_indices'],unrestricted_mask['insertion_gaps'],max_cells)
    for name in MODELS:
        mask=masks(components,name);result=baseline if name=='UNRESTRICTED' else align_masked(source,target,mask['character_indices'],mask['insertion_gaps'],max_cells)
        if result['status']=='COMPLETE' and baseline['status']=='COMPLETE':
            assert result['minimum_cost']>=baseline['minimum_cost'];atmin=result['minimum_cost']==baseline['minimum_cost']
        else:atmin=None if result['status']=='CENSORED' else False
        base['models'][name]=dict(mask=mask,**result,at_global_minimum=atmin,
            nonidentical_protected_core_global_fit=bool(source!=target and mask['protected_characters']>0 and atmin))
    return base

def summarize(records):
    from collections import Counter
    classes=sorted({r['pair_class'] for r in records});table={}
    for cls in classes:
        rr=[r for r in records if r['pair_class']==cls];table[cls]={}
        for model in MODELS:
            mm=[r['models'][model] for r in rr];finite=[m for m in mm if m['status']=='COMPLETE']
            table[cls][model]=dict(pairs=len(rr),statuses=dict(sorted(Counter(m['status'] for m in mm).items())),
                global_min_attained=sum(m.get('at_global_minimum') is True for m in mm),finite_higher_cost=sum(m['status']=='COMPLETE' and m.get('at_global_minimum') is False for m in mm),
                ambiguous_minimum_paths=sum(int(m['minimum_path_count'])>1 for m in finite),
                universal_output_support=sum(m.get('mask',{}).get('universal_output_support',False) for m in mm),
                nonidentical_protected_core_global_fits=sum(m.get('nonidentical_protected_core_global_fit',False) for m in mm))
    rr=[r for r in records if r['pair_class']=='COMPLETE_UNFLAGGED'];failed=[r for r in rr if r['models']['B2']['status']=='INCOMPATIBLE' or r['models']['B2']['status']=='COMPLETE' and not r['models']['B2']['at_global_minimum']]
    censored=[r for r in rr if r['models']['B2']['status']=='CENSORED']
    return dict(pairs=len(records),models=list(MODELS),classes=table,HJ2='REFUTED_FIXED_SHAPE' if failed else 'UNRESOLVED_CENSORED' if censored else 'SUPPORTED_ON_FIXED_PAIRS',HJ2_failure_pair_ids=[r['pair_id'] for r in failed],HJ2_censored_pair_ids=[r['pair_id'] for r in censored],nonidentical_unflagged_protected_core_B2_exists=any(r['models']['B2'].get('nonidentical_protected_core_global_fit',False) for r in rr),known_boundaries_supplied=True,no_native_language_or_phonological_rule_identified=True)
