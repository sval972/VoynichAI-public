"""Resource policy and exact completed-negative trajectory comparison."""
def limits(old):
    if old.get('status')!='IMPOSSIBLE' or old.get('stop_reason') is not None:raise ValueError('Only completed old negatives eligible')
    if any(type(old.get(k)) is not int or not 0<=old[k]<=100000 for k in ['nodes','states']):raise ValueError('Qualified old total counters required')
    return dict(max_nodes=max(1,old['nodes']),max_states=max(1,old['states']),max_seconds=60)

def compare_completed(old,new):
    errors=[]
    for k in ['status','stop_reason','witness','full_sparse_key','nodes','states','original_domain','max_expanded_units','parent_status','negative_certificate']:
        if new.get(k)!=old.get(k):errors.append('total.'+k)
    a=old.get('branches',[]);b=new.get('branches',[])
    if len(a)!=len(b):errors.append('branch_count')
    else:
        for i,(x,y) in enumerate(zip(a,b)):
            for k in ['expanded_unit','status','reason','empty_factor_index']:
                if x.get(k)!=y.get(k):errors.append('branch'+str(i)+'.'+k)
            sx=x.get('solver_result');sy=y.get('solver_result')
            if (sx is None)!=(sy is None):errors.append('branch'+str(i)+'.solver_presence')
            elif sx is not None:
                for k in ['status','witness','negative_certificate','nodes','states','original_domain','stop_reason']:
                    if sx.get(k)!=sy.get(k):errors.append('branch'+str(i)+'.solver.'+k)
    return dict(status='EXACT_COMPLETED_WALK' if not errors else 'MISMATCH',differences=errors,old_nodes=old['nodes'],new_nodes=new['nodes'],old_states=old['states'],new_states=new['states'],no_additional_accepted_search_step=not errors)
