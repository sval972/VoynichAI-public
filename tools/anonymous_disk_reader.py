"""Use only anonymous partial state bijections and equality-group links."""
from itertools import permutations

def predict(fit,alphabet,offers):
    states=list(fit)
    profiles={}
    for s,rows in fit.items():
        assert len(set(rows.values()))==len(rows)
        for g,c in rows.items():profiles.setdefault(g,{})[s]=c
    assert len(profiles)<=len(alphabet)
    edges={(a,b):{v:fit[b][g] for g,v in fit[a].items() if g in fit[b]}
           for a,b in permutations(states,2)}
    out={}
    for handle,b,g in offers:
        profile=profiles.get(g,{})
        if b in profile:free={profile[b]}
        else:
            free=set(alphabet)-set(fit[b].values())
            for other,sign in fit[b].items():
                theirs=profiles[other]
                if all(theirs.get(s,v)==v for s,v in profile.items()):free.add(sign)
        predictions=set()
        for a,v in profile.items():
            if a==b:continue
            for c in states:
                if c in (a,b):continue
                u_map=edges[a,b];v_map=edges[a,c]
                for x,sign in v_map.items():
                    if sign==v and x in u_map and u_map[x] in v_map:
                        predictions.add(v_map[u_map[x]])
        out[handle]=dict(disk=sorted(predictions),free=sorted(free),peer=bool(profile))
    return out

def test_small():
    # Enumerate all independent state permutations and ALL group-to-letter maps,
    # allowing two unrelated equality groups to be the same hidden letter.
    from itertools import product
    chars=(0,1,2)
    fit={0:{"g":1,"h":2},1:{"h":0},2:{"g":2}}
    guesses=predict(fit,chars,[("q",1,"g")])["q"]["free"]
    seen=set()
    for rings in product(permutations(chars),repeat=3):
        for g,h in product(chars,repeat=2):
            hidden={"g":g,"h":h}
            if all(rings[s][hidden[group]]==value for s,rows in fit.items() for group,value in rows.items()):seen.add(rings[1][g])
    assert sorted(seen)==guesses
    # Real rotations on four signs; delete one A-to-B edge and retain its square.
    for key in permutations(range(4)):
        f={s:{g:key[(g+s)%4] for g in range(4)} for s in range(3)}
        ans=f[1].pop(2)
        assert predict(f,set(key),[("q",1,2)])["q"]["disk"]==[ans]
    # Here the two relative maps fail to commute. The exercise uses an ordinary
    # sign, with two unseen training cells in B so its independent completion is free.
    noncyclic={0:{i:i for i in range(4)},1:{0:0,3:2},2:dict(enumerate((0,2,3,1)))}
    r=predict(noncyclic,set(range(4)),[("q",1,1)])["q"]
    assert r["disk"]==[3] and r["free"]==[1,3]  # Full B=(0,1,3,2) actually returns 1.
