"""Descriptive cost of reserving more letters. No query identities or new scores."""
from collections import Counter
import json

from tools.book_iv_source_pilot import library, OUT, save


def previous_distances(s):
    seen={}
    result=[]
    for i,c in enumerate(s):
        result.append(i-seen[c] if c in seen else 0)
        seen[c]=i
    return bytes(result)


def main():
    rows=json.loads((OUT/"mask.json").read_bytes())
    old=json.loads((OUT/"pilot.json").read_bytes())["offsets"]
    bodies=[p.body for p in library() if p.witness not in ("LEV","DOUAI182")]
    by_k={}
    for k in range(1,10):
        counts=Counter(previous_distances(s[i:i+k]) for s in bodies for i in range(len(s)-k+1))
        total=sum(counts.values())
        singles=sum(n==1 for n in counts.values())
        if str(k) in old:
            assert (total,len(counts),singles)==tuple(old[str(k)][f] for f in ("offsets","patterns","singleton_offsets"))
        by_k[k]=dict(source_offsets=total,literal_unique=singles,
                     val_lines_by_reserved_slots={h:sum(x["length"]>=k+h for x in rows if x["split"]=="validation")
                                                  for h in (1,2,3)})
    save("geometry_tradeoff.json",by_k)
    print(by_k)


if __name__=="__main__":
    main()
