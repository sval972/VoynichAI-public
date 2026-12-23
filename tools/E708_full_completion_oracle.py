from itertools import permutations

def independent_forecast(units,maps,alphabet,observed_scope):
    keys=[]
    for values in permutations(alphabet,len(observed_scope)):
        key=dict(zip(observed_scope,values,strict=True))
        if any(all(key[u]==ch for u,ch in m.items()) for m in maps):keys.append(key)
    positions=[]
    for i,u in enumerate(units):
        values=sorted({k[u] for k in keys});explicit=bool(maps) and all(u in m for m in maps);emitted=values[0] if len(values)==1 and explicit else None
        positions.append(dict(position=i,unit=u,possible_values=values,explicit_in_every_partial_map=explicit,emitted_character=emitted,status='EMIT' if emitted is not None else ('EMPTY_MODEL' if not maps else 'ABSTAIN_MISSING_OR_CONFLICTING'),conditional_unique_uncovered=len(values)==1 and not explicit))
    return dict(policy='EXPLICIT_IN_EVERY_PARTIAL_MAP_ONLY',positions=positions,partial_maps=len(maps),full_completion_count_not_summed=True,no_arbitrary_padding=True),len(keys)
