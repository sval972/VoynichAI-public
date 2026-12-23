"""Exact union inclusion of finite injective partial-map cylinders.

All units share one finite value domain. Values absent from all tested maps are
exchangeable; one available representative suffices, preserving capacity.
This is an independent coverage oracle, not a code/lexicon inference engine.
"""

def cylinder_covered(source, targets, units, values, max_nodes=100000):
    if (not isinstance(units,(list,tuple)) or not units or len(units)>64
            or len(set(units))!=len(units) or any(type(u) is not int or u<0 for u in units)):
        raise ValueError('Distinct supplied integer inventory required')
    if (not isinstance(values,(list,tuple)) or not values or len(values)>4096
            or len(set(values))!=len(values) or any(type(v) is not str or not v for v in values)):
        raise ValueError('Common finite literal value domain required')
    if type(max_nodes) is not int or max_nodes<1:raise ValueError('Positive node cap required')
    domain=set(values);inventory=set(units)
    def validate(pairs):
        if not isinstance(pairs,(list,tuple)) or any(not isinstance(p,(list,tuple)) or len(p)!=2 for p in pairs):raise ValueError('Literal binding pairs required')
        key=dict(pairs)
        if len(key)!=len(pairs) or not set(key)<=inventory or any(v not in domain for v in key.values()) or len(set(key.values()))!=len(key):raise ValueError('Injective domain binding required')
        return key
    initial=validate(source)
    if not isinstance(targets,(list,tuple)):raise ValueError('Finite target list required')
    covers=[validate(t) for t in targets]
    if len(values)<len(units):return dict(status='COVERED',nodes=0,counterexample=None,empty_full_completion_space=True)
    distinguished=set(initial.values())|{v for t in covers for v in t.values()}
    ordered=[v for v in values if v in distinguished]
    anonymous=[v for v in values if v not in distinguished]
    key=dict(initial);used=set(key.values());nodes=0;cause=False;counterexample=None
    def witness():
        result=dict(key);remaining=(v for v in values if v not in used)
        for u in units:
            if u not in result:result[u]=next(remaining)
        assert len(set(result.values()))==len(units)
        return [[u,result[u]] for u in units]
    def visit(active):
        nonlocal nodes,cause,counterexample
        if nodes>=max_nodes:cause=True;return False
        nodes+=1
        compatible=[t for t in active if all(u not in key or key[u]==v for u,v in t.items())]
        if any(all(u in key for u in t) for t in compatible):return True
        if not compatible:counterexample=witness();return False
        candidates={u for t in compatible for u in t if u not in key}
        # Every active cover misses at least one entry; unrelated units can stay free.
        unit=min(candidates,key=lambda u:(-sum(u in t for t in compatible),units.index(u)))
        choices=[v for v in ordered if v not in used]
        representative=next((v for v in anonymous if v not in used),None)
        if representative is not None:choices.append(representative)
        for value in choices:
            key[unit]=value;used.add(value)
            covered=visit(compatible)
            used.remove(value);del key[unit]
            if not covered:return False
        return True
    answer=visit(covers)
    status='COVERED' if answer else ('UNKNOWN_CENSORED' if cause else 'NOT_COVERED')
    if counterexample is not None:
        full=dict(counterexample)
        assert all(full[u]==v for u,v in initial.items())
        assert not any(all(full[u]==v for u,v in t.items()) for t in covers)
    return dict(status=status,nodes=nodes,counterexample=counterexample,
                distinguished_value_count=len(distinguished),anonymous_value_count=len(anonymous),
                common_domain_required=True)


def compare_unions(left, right, units, values, max_nodes=100000, max_calls=100000):
    if type(max_calls) is not int or max_calls<1:raise ValueError('Positive call cap required')
    records=[]
    for direction,source,targets in [('LEFT_IN_RIGHT',left,right),('RIGHT_IN_LEFT',right,left)]:
        for index,cylinder in enumerate(source):
            if len(records)>=max_calls:return dict(status='UNKNOWN_CENSORED',checks=records,stop_reason='CALL_CAP')
            result=cylinder_covered(cylinder,targets,units,values,max_nodes=max_nodes)
            records.append(dict(direction=direction,cylinder_index=index,result=result))
            if result['status']=='NOT_COVERED':return dict(status='DIFFERENT',checks=records,counterexample=result['counterexample'])
            if result['status']=='UNKNOWN_CENSORED':return dict(status='UNKNOWN_CENSORED',checks=records,stop_reason='NODE_CAP')
    return dict(status='EQUAL',checks=records,counterexample=None)
