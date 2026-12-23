"""Independent proof replay using raw rewritten words for every panel-local pair."""
from collections import Counter
from itertools import combinations


def verify(panels,cert,cap=30):
    bags=[]; alphabets=[]; impacts=[]
    for panel in panels:
        labels=sorted(set().union(*(set(w) for w in panel)))
        assert all(type(s) is int for s in labels) and labels==list(range(len(labels)))
        alphabets.append(labels)
        counts=[]; affected=[]
        for join in [None,*combinations(labels,2)]:
            freq=Counter(); change=0
            for w in panel:
                assert w
                after=[join[0] if join and x==join[1] else x for x in w]
                freq[tuple(sorted(after.count(x) for x in set(after)))]+=1
                change+=len(set(after))!=len(set(w))
            counts.append(freq);affected.append(change)
        bags.append(counts); impacts.append(max(affected))
    axes=sorted(set().union(*(set(f) for panel in bags for f in panel)))
    length_counts=[Counter(map(len,p)) for p in panels]
    lengths={k:max(c[k] for c in length_counts) for k in set().union(*length_counts)}
    length_floor=sum(lengths.values())
    identity=sum(max(row[0][s] for row in bags) for s in axes)
    assert (length_floor,identity,impacts)==(cert["length_floor"],cert["identity_profile_floor"],cert["max_affected"])
    def decode_pair(labels,pair):
        opts=[None,*combinations(labels,2)]
        if pair is not None:assert len(pair)==2 and all(type(s) is int for s in pair)
        return opts.index(None if pair is None else tuple(pair))
    chosen=[freq[decode_pair(labels,pair)] for freq,labels,pair in
            zip(bags,alphabets,cert["attaining_choices"],strict=True)]
    upper=sum(max(c[s] for c in chosen) for s in axes)
    floor={s:max(min(f[s] for f in panel) for panel in bags) for s in axes}
    def audit_tree(bounds,tree):
        if tree is None:
            return max(identity-sum(impacts),sum(max(lengths[n],sum(bounds[s] for s in axes if sum(s)==n))
                                                 for n in lengths))
        i,children=tree
        assert type(i) is int and 0<=i<len(bags) and isinstance(children,dict)
        paths=set()
        for f in bags[i]:
            assert any(f[s]>bounds[s] for s in axes)
            paths.add(tuple(max(bounds[s],f[s]) for s in axes))
        assert set(children)<=set(map(str,range(len(paths))))
        return min(audit_tree(dict(zip(axes,path)),children.get(str(j)))
                   for j,path in enumerate(sorted(paths)))
    low=audit_tree(floor,cert["tree"])
    assert (low,upper)==(cert["profile_lower"],cert["profile_upper"]) and low<=upper
    witness=cert["construction"]
    items=witness["items"]
    assert all(list(w)==sorted(w) and w and all(type(s) is int and s>=0 for s in w) for w in items)
    for panel,labels,key in zip(panels,alphabets,witness["maps"],strict=True):
        assert len(key)==len(labels) and len(set(key))>=len(labels)-1
        assert all(type(k) is int and k>=0 for k in key)
        unused=Counter(map(tuple,items))
        for word in panel:
            form=tuple(sorted(key[s] for s in word))
            assert unused[form]>0
            unused[form]-=1
    assert low<=len(items)
    return dict(length=length_floor,profile_interval=[low,upper],clear_slot_interval=[low,len(items)],
                decision="excluded" if low>cap else "compatible" if len(items)<=cap else "unresolved")
