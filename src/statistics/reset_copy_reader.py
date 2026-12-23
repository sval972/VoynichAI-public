"""Conditional nonerasing immediate-copy reader; reset is explicit, not inferred."""
from collections import Counter

def decode_copy(units,key,eligible,initial=None):
    if initial is not None and (not isinstance(initial,str) or len(initial)!=1):
        raise ValueError('Initial memory must be one character or undefined')
    if any(v is not None and (not isinstance(v,str) or not v) for v in key.values()):
        raise ValueError('Literal chunks must be nonempty strings')
    if any(not isinstance(c,str) or len(c)!=1 for c in eligible):
        raise ValueError('Eligibility is a set of individual characters')
    memory=initial;pieces=[]
    for i,u in enumerate(units):
        if u not in key:raise ValueError('Unknown source unit')
        literal=key[u]
        if literal is None:
            if memory is None or memory not in eligible:
                return dict(status='UNDEFINED_COPY_CONTEXT',text=None,failed_position=i,final_memory=memory)
            pieces.append(memory)
        else:
            pieces.append(literal);memory=literal[-1]
    return dict(status='DEFINED',text=''.join(pieces),failed_position=None,final_memory=memory)

def initial_unit_inventory(rows):
    """Rows carry unique type_index, units and occurrence weight; no text rewriting."""
    all_types=Counter();positions=Counter();starts=Counter();start_occ=Counter();refs={};seen=set()
    for row in rows:
        i=row['type_index'];units=row['units'];weight=row['occurrences']
        if i in seen or not units or type(weight) is not int or weight<1:raise ValueError('Invalid or duplicate source type row')
        seen.add(i)
        for u in set(units):all_types[u]+=1
        for u in units:positions[u]+=weight
        first=units[0];starts[first]+=1;start_occ[first]+=weight;refs.setdefault(first,[]).append(i)
    return dict(type_rows=len(rows),units=[dict(unit=u,containing_type_count=all_types[u],weighted_unit_positions=positions[u],initial_type_count=starts[u],initial_occurrences=start_occ[u],initial_type_indices=sorted(refs.get(u,[]))) for u in sorted(all_types)],not_initially_observed_units=sorted(set(all_types)-set(starts)),observed_initial_units=sorted(starts),operator_candidate_list_is_necessary_only=True)
