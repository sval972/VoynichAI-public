"""Append OR-route groups without reorienting already oriented observations."""
def append_route_groups(original_raws,route_groups,label_to_atom,direction):
    if direction not in ['FORWARD','REVERSED_UNITS']:raise ValueError('Explicit formal-unit direction required')
    if not isinstance(label_to_atom,dict) or not label_to_atom or len(set(label_to_atom.values()))!=len(label_to_atom) or any(type(k) is not str or not k or type(v) is not str or len(v)!=1 for k,v in label_to_atom.items()):raise ValueError('Bijective supplied formal label/scalar map required')
    alphabet=set(label_to_atom.values())
    if not isinstance(original_raws,list) or not original_raws or any(type(r) is not str or not r or not set(r)<=alphabet for r in original_raws):raise ValueError('Existing oriented literal raws required')
    if not isinstance(route_groups,list) or any(not isinstance(g,list) or not g or any(not isinstance(path,list) or not path or any(code not in label_to_atom for code in path) for path in g) or len({tuple(path) for path in g})!=len(g) for g in route_groups):raise ValueError('Distinct nonempty supplied source routes required')
    groups=[[r] for r in original_raws]
    for routes in route_groups:groups.append([''.join(label_to_atom[code] for code in (path[::-1] if direction=='REVERSED_UNITS' else path)) for path in routes])
    return groups
