"""E2388 historical reader. Operates on offered strings, maps and a public library."""
from collections import defaultdict
from functools import lru_cache
from .core import ALPHABET, ROWS, lock, spans, pattern, variants


def fixed_prefix(catalog, prefix, key, future_slots):
    """A missing fitted value cannot silently remove competing offsets."""
    if any(sign not in key for sign in prefix):
        row=lock(catalog, {}, "", future_slots)
        row.update(prefix_length=len(prefix), missing_fit=True)
    else:
        row=lock(catalog, key, prefix, future_slots)
    row["unmapped_prefix_signs"]=sorted(set(prefix)-set(key))
    row["possible_rows"]={sign:ROWS[value] for sign,value in key.items()}
    return row


@lru_cache(maxsize=100000)
def bindings(piece, signature):
    return tuple(encoded for encoded in variants(piece) if pattern(encoded)==signature)


def free_prefix(catalog, prefix, future_slots):
    if not prefix:
        return fixed_prefix(catalog, "", {}, future_slots)
    signature=pattern(prefix)
    letters=[set() for _ in range(future_slots)]
    inverse={s:set() for s in set(prefix)}
    new=set()
    work, addresses, loc, count=set(),set(),None,0
    common_spans=None
    for passage in catalog:
        body=passage.body
        for offset in range(len(body)-len(prefix)+1):
            start=offset+len(prefix)
            possibilities=bindings(body[offset:start], signature)
            if not possibilities:
                continue
            count+=1
            loc=[passage.witness,passage.address,offset]
            work.add("PS" if passage.witness.startswith("BNF") else passage.witness)
            addresses.add(passage.address)
            for j,opts in enumerate(letters):
                opts.add(body[start+j:start+j+1])
            if common_spans is None or common_spans:
                found=spans(passage.words,start,future_slots)
                common_spans=found if common_spans is None else common_spans & found
            for projected in possibilities:
                for x,v in zip(prefix,projected,strict=True):
                    inverse[x].update(ROWS[v])
                if len(new)<len(ALPHABET):
                    for v in set(ALPHABET)-set(projected):
                        new.update(ROWS[v])
    possible_rows={x:"".join(sorted(vals)) for x,vals in inverse.items()}
    for x in set(ALPHABET)-set(prefix):
        possible_rows[x]="".join(sorted(new))
    return dict(prefix_length=len(prefix),candidates=count,
                work=next(iter(work)) if len(work)==1 else None,
                address=next(iter(addresses)) if len(addresses)==1 else None,
                location=loc if count==1 else None,
                letters=[next(iter(v)) if len(v)==1 and "" not in v else None for v in letters],
                word_spans=sorted(common_spans or []), possible_rows=possible_rows)


def acceptance(forecast, signs):
    letters=forecast["letters"]
    if len(signs)!=len(letters):
        raise ValueError("Continuation length changed after forecast commitment")
    sets=[forecast["possible_rows"].get(s,"") for s in signs]
    singletons=[bool(x and v==x) for x,v in zip(letters,sets,strict=True)]
    compatible=[bool(x and x in v) for x,v in zip(letters,sets,strict=True)]
    two_distinct=len({x for x,c in zip(letters,singletons) if c})>=2
    return dict(accepted=bool(forecast["address"] and len(signs)==3 and all(compatible) and two_distinct),
                independently_readable=singletons,compatible=compatible,
                unmapped_future=any(s not in forecast["possible_rows"] for s in signs),
                unmapped_future_signs=sorted(set(signs)-set(forecast["possible_rows"])))
