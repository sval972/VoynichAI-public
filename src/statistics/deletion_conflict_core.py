"""Conservative deletion shrinker for an authenticated unsatisfiable premise.

The caller authenticates the starting negative and decision callback. A censor
never removes a group or establishes irreducibility. No minimum-size claim.
"""
def shrink_conflict(group_indices,order,decide,premise_id):
    if not isinstance(group_indices,(list,tuple)) or not group_indices or len(group_indices)>128 or len(set(group_indices))!=len(group_indices) or any(type(g) is not int or g<0 for g in group_indices) or not isinstance(order,(list,tuple)) or len(order)!=len(group_indices) or set(order)!=set(group_indices):raise ValueError('Bounded distinct group IDs and an exact deletion permutation required')
    if type(premise_id) is not str or not 1<=len(premise_id)<=256 or not callable(decide):raise ValueError('Authenticated caller premise identity and callback required')
    current=set(group_indices);history=[];positive={}
    for g in order:
        if g not in current:continue
        candidate=sorted(current-{g});r=decide(candidate)
        if r['status'] not in ['POSSIBLE','IMPOSSIBLE','UNKNOWN_CENSORED']:raise ValueError('Qualified decision status required')
        step=len(history);history.append(dict(removed_group=g,candidate_group_indices=candidate,result=r))
        if r['status']=='IMPOSSIBLE':current.remove(g)
        elif r['status']=='POSSIBLE':positive[g]=step
    core=sorted(current);witness_steps={g:positive[g] for g in core if g in positive}
    return dict(premise_id=premise_id,core_group_indices=core,history=history,positive_history_indices=witness_steps,irreducibility='DELETION_IRREDUCIBLE' if len(witness_steps)==len(core) else 'UNRESOLVED_DELETIONS',core_negative_inherited_from_bound_premise_and_completed_deletions=True,not_minimum_cardinality_claim=True)
