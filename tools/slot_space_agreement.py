"""Compare frozen E2401 row and report schemas, ranks and releases."""
from collections import defaultdict
from math import isfinite

METHODS=("SPELL","EDGE","LENGTH")
FIELDS={"sheet","locus","index","gold","slot","alternatives","cross","known","input_id",*METHODS}


def number(a,b):
    if a is None or b is None:
        assert a is None and b is None, "undefined score mismatch"
        return
    assert type(a) in (int,float) and type(b) in (int,float) and isfinite(a) and isfinite(b)
    if a==0 or b==0:
        assert a==b, "zero strength mismatch"
    else:
        assert abs(a-b)<=1e-9*max(abs(a),abs(b)), "strength mismatch"


def exact(a,b):
    assert type(a)==type(b) and a==b, "exact value mismatch"


def report_fields(a,b):
    assert isinstance(a,dict) and isinstance(b,dict) and a.keys()==b.keys(), "report fields"
    for k,x in a.items():
        y=b[k]
        if k=="minimum_score":
            number(x,y)
        elif isinstance(x,dict):
            report_fields(x,y)
        else:
            exact(x,y)


def ranks(rows,m):
    groups=defaultdict(list)
    for i,r in enumerate(rows):
        score,_=r[m]
        if score is not None:
            groups[score].append(i)
    return [groups[v] for v in sorted(groups,reverse=True)]


def check(producer,audit):
    assert set(producer)==set(audit)=={"rows","report","extra","runtime"}
    left,right=producer["rows"],audit["rows"]
    for a,b in zip(left,right,strict=True):
        assert a.keys()==b.keys()==FIELDS
        for k in FIELDS-set(METHODS):
            if k=="alternatives":
                assert isinstance(a[k],list) and isinstance(b[k],list)
                for x,y in zip(a[k],b[k],strict=True):
                    exact(x,y)
            else:
                exact(a[k],b[k])
        for m in METHODS:
            s,x=a[m]
            t,y=b[m]
            number(s,t)
            exact(x,y)
            assert s is not None or x is None
    report_fields(producer["report"],audit["report"])
    report_fields(producer["extra"],audit["extra"])
    for m in METHODS:
        assert ranks(left,m)==ranks(right,m), "strength order or tie block mismatch"
        def releases(data):
            extra=data["extra"]
            for omit,panel in [(None,extra["overall"]),*sorted(extra["omissions"].items())]:
                floor=panel["curves"][m]["minimum_score"]
                yield [i for i,r in enumerate(data["rows"]) if r["sheet"]!=omit and r[m][1] is not None
                       and floor is not None and r[m][0]>=floor]
        assert list(releases(producer))==list(releases(audit)), "threshold decisions"
