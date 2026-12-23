"""Fit-fold-only E013 retrieval. Project run groups first, then only accepted word arrays."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import sqlite3

ROOT=Path("results/feasibility/abbr_direction")
OUT=Path("results/preparation/phase1/mark_identity_practice")
def digest(raw):return sha256(raw).hexdigest()

def fit_pairs():
    commit=json.loads((ROOT/"custody_commitment.json").read_bytes())
    key=(ROOT/"opened_custody_key.json").read_bytes()
    assert digest(key)==commit["key_sha256"]
    meta=json.loads(key)
    archive=json.loads(Path("results/preparation/phase1/expansion_admission/counts.json").read_bytes())
    assert archive["source_commitment"]==commit["key_sha256"]
    for ident,entry in meta["offers"].items():
        if entry["kind"]!="true":continue
        name=entry["collection"]
        counts=meta["support"][name]["family_tokens"];fit=set();totals=[0,0]
        for group,n in sorted(counts.items(),key=lambda z:(-z[1],z[0])):
            fold=int(totals[0]>totals[1]);totals[fold]+=n
            if fold==0:fit.add(group)
        earlier=archive["collections"][name]
        assert set(counts)-fit==set(earlier["groups"]) and totals==earlier["tokens_by_fold"]
        assert len(fit)=={"Fontenay":20,"BnF24432":6}[name]
        raw=(Path("tmp/abbr_direction_blind")/(ident+".json")).read_bytes()
        assert digest(raw)==entry["sha256"]==commit["offers"][ident]
        db=sqlite3.connect(":memory:")
        db.execute("create table document(bytes text)")
        db.execute("insert into document values(cast(? as text))",(raw,))
        del raw
        db.execute("create table allowed(id text primary key,original text)")
        db.executemany("insert into allowed values(?,?)",[(entry["groups"][g],g) for g in fit])
        assert db.execute("select json_extract(bytes,'$.id') from document").fetchone()==(ident,)
        sides=[]
        for side in (1-entry["expanded_side"],entry["expanded_side"]):
            # The first query exposes only group handles and indices in fold zero.
            idx=db.execute("""select r.key, a.original from document,json_each(bytes,?) r
                    join allowed a on a.id=json_extract(r.value,'$.group') order by r.key""",
                    (f"$.sides[{side}].runs",)).fetchall()
            runs={};ordinal=Counter()
            for i,g in idx:
                assert g in fit and type(i) is int
                base=f"$.sides[{side}].runs[{i}]"
                # SQL checks group eligibility again before extracting this one run.
                data,=db.execute("""select json_extract(bytes,?) from document
                  join allowed a on a.id=json_extract(bytes,?) where a.original=?""",
                  (base+".words",base+".group",g)).fetchone()
                runs[g,ordinal[g]]=tuple(map(tuple,json.loads(data)));ordinal[g]+=1
            assert set(ordinal)==fit
            sides.append(runs)
        db.close()
        source,target=sides;assert source.keys()==target.keys()
        rows=[(g,x,y) for g,i in sorted(source) for x,y in zip(source[g,i],target[g,i],strict=True)]
        assert Counter(g for g,_,_ in rows)=={g:counts[g] for g in fit}
        yield name,rows,dict(offer_hash=entry["sha256"],key_hash=commit["key_sha256"],fit_groups=sorted(fit),
                             both_sides_aligned_runs=len(source),fit_words=len(rows))

if __name__=="__main__":
    from tools.actual_line_roster import put
    put(OUT/"fit_custody.json",{n:r for n,_,r in fit_pairs()})
