"""Conservative prediction from COMPLETE disjunctions of partial literal keys."""

def forecast_partial_disjunction(units,maps,alphabet,observed_scope):
    if not alphabet or len(set(alphabet))!=len(alphabet) or any(not isinstance(c,str) or len(c)!=1 for c in alphabet):raise ValueError('Single-codepoint alphabet required')
    if len(set(observed_scope))!=len(observed_scope) or len(observed_scope)>len(alphabet) or any(not isinstance(u,str) or not u for u in observed_scope):raise ValueError('Valid observed scope required')
    scope=set(observed_scope);letters=set(alphabet)
    if any(u not in scope for u in units):raise ValueError('Undeclared probe unit')
    for m in maps:
        if not set(m)<=scope or len(set(m.values()))!=len(m) or not set(m.values())<=letters:raise ValueError('Invalid partial injection')
    results=[]
    for i,u in enumerate(units):
        possible=set();explicit=bool(maps) and all(u in m for m in maps)
        for m in maps:possible.update([m[u]] if u in m else letters-set(m.values()))
        emitted=next(iter(possible)) if explicit and len(possible)==1 else None
        results.append(dict(position=i,unit=u,possible_values=sorted(possible),explicit_in_every_partial_map=explicit,emitted_character=emitted,status='EMIT' if emitted is not None else ('EMPTY_MODEL' if not maps else 'ABSTAIN_MISSING_OR_CONFLICTING'),conditional_unique_uncovered=len(possible)==1 and not explicit))
    return dict(policy='EXPLICIT_IN_EVERY_PARTIAL_MAP_ONLY',positions=results,partial_maps=len(maps),full_completion_count_not_summed=True,no_arbitrary_padding=True)
