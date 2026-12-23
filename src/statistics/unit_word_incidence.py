"""Co-occurrence components of opaque units, preserving every word occurrence."""
def components(encoded):
    if not encoded or any(not row or any(type(u) is not int or u<0 for u in row) for row in encoded):raise ValueError('Nonempty opaque integer word sequences required')
    parent={u:u for row in encoded for u in row}
    def root(u):
        while parent[u]!=u:parent[u]=parent[parent[u]];u=parent[u]
        return u
    for row in encoded:
        anchor=row[0]
        for u in row[1:]:
            a,b=root(anchor),root(u)
            if a!=b:parent[max(a,b)]=min(a,b)
    groups={}
    for u in sorted(parent):groups.setdefault(root(u),[]).append(u)
    output=[]
    for units in sorted(groups.values(),key=lambda v:v[0]):
        domain=set(units);indices=[i for i,row in enumerate(encoded) if set(row)&domain]
        assert all(set(encoded[i])<=domain for i in indices)
        single=len(units)==1 and all(encoded[i]==[units[0]] or tuple(encoded[i])==(units[0],) for i in indices)
        output.append(dict(unit_ids=units,source_word_indices=indices,unit_occurrences=sum(len(encoded[i]) for i in indices),one_unit_only_component=single))
    return output

def replacement_domain(unit,truth_key,vocabulary,maximum=16):
    if unit not in truth_key or type(maximum) is not int or maximum<1:raise ValueError('Observed unit and positive bound required')
    if any(type(v) is not str or not v for v in truth_key.values()) or len(truth_key.values())!=len(set(truth_key.values())):raise ValueError('Injective nonempty actual key required')
    used={v for u,v in truth_key.items() if u!=unit}
    return sorted({w for w in vocabulary if type(w) is str and 1<=len(w)<=maximum and w not in used})
