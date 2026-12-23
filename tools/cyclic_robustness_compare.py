"""Only tighten separately certified results for the same input and original target.

The caller supplies authenticated auditor outputs. Collectors must bind each to
the immutable audited record and its producer certificates at publication.
"""
from tools.cyclic_robustness import stamp


def tighten(rows, observed, relaxed):
    count=sum(map(len,rows))
    target=(count+1)//2
    for ghost,item in [(False,observed),(True,relaxed)]:
        if item["binding"]!=stamp(rows,ghost) or item["target"]!=target or item["n"]!=count:
            raise ValueError("different stream, reset roster, target, or private-partner scope")
    summaries=[]
    for ghost,item in [(False,observed),(True,relaxed)]:
        lower=max(item["lower"],relaxed["lower"]) if not ghost else item["lower"]
        uppers=[v for v in (item["upper"],observed["upper"] if ghost else None) if v is not None]
        upper=min(uppers,default=None)
        capacity_sources=[item] if ghost else [item,relaxed]
        maxima=[v["max_retained_upper"] for v in capacity_sources if "max_retained_upper" in v]
        cap=min(maxima,default=None)
        impossible=any(v["impossible"] for v in capacity_sources)
        if upper is not None and (lower>upper or impossible):
            raise ValueError("certificates contradict inclusion between the scopes")
        summaries.append(dict(ghost=ghost,lower=lower,upper=upper,impossible=impossible,
                              max_retained_upper=cap,
                              lower_from_ghost=not ghost and relaxed["lower"]>item["lower"],
                              upper_from_observable=ghost and upper is not None and upper!=item["upper"],
                              impossible_from_ghost=not ghost and not item["impossible"] and relaxed["impossible"],
                              max_retained_from_ghost=not ghost and cap!=item.get("max_retained_upper")))
    return summaries
