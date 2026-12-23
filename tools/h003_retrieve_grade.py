"""Separate process. Check both predictions against the external commitment first."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path
import json
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from h003_retrieve import (EXPECTED, ROOT, OUT, PRIVATE, METHODS, bind, check, digest,
                            metadata, pins, project, save)


def verified(path, checksum):
    check(path.resolve(strict=True) == path and path.stat().st_size <= 8*1024**2)
    data = path.read_bytes()
    check(digest(data) == checksum)
    return json.loads(data)


def verify_all(checksum):
    seal = verified(OUT/"seal.json", checksum)
    check(set(seal["collections"]) == set(EXPECTED) and seal["program"] == pins())
    ready = {}
    for meta in metadata():
        name = meta[0]
        receipt = seal["collections"][name]
        written = project(meta, 1-meta[2]["expanded_side"])
        rows = verified(PRIVATE/(name+".json"), receipt["records"])
        check(bind(written, rows) == receipt)
        ready[name] = meta, written, rows
    check(set(ready) == set(EXPECTED))
    return ready


def align(written, answers, records):
    rows = []
    for (g, xs), (h, ys) in zip(written, answers, strict=True):
        check(g == h)
        rows.extend((g, x, y) for x, y in zip(xs, ys, strict=True))
    joined = []
    for (g,x,y), (absent, n, k, *calls) in zip(rows, records, strict=True):
        check(type(absent) is bool and type(n) is type(k) is int and 0 <= k <= n)
        check(len(calls) == 4 and calls[3] is None)
        check((calls[0] is not None) == (k == 1) and (calls[1] is not None) == (n == 1))
        check(n != 1 or calls[1] == calls[2])
        check(n or not any(calls))
        joined.append((g,x,y,absent,n,k,[tuple(c) if c else None for c in calls]))
    return joined


def tally(rows, unchanged):
    changed = sum(x != y for _, x, y, *_ in rows)
    out = dict(words=len(rows), changed=changed,
               candidates=[sum(min(r[4],2)==i for r in rows) for i in range(3)],
               supported=[sum(min(r[5],2)==i for r in rows) for i in range(3)])
    for i, m in enumerate(METHODS):
        c = w = f = no = no_unmodified = 0
        for g, x, y, _, _, _, calls in rows:
            z = calls[i]
            if z is None:
                no += 1
            elif x == y:
                f += 1
            elif z == y:
                c += 1
                no_unmodified += not (unchanged.get(y,set()) - {g})
            else:
                w += 1
        out[m] = dict(C=c,W=w,F=f,no=no,net=c-w-f,no_unmodified=no_unmodified)
    return out


def score(joined):
    written, unchanged = defaultdict(set), defaultdict(set)
    for g,x,y,*_ in joined:
        written[x].add(g)
        if x == y:
            unchanged[x].add(g)
    buckets = defaultdict(list)
    for row in joined:
        g,x,y,absent,_,_,calls = row
        check(absent is (not (written[x]-{g})))
        check(all(z is None or (x != z and written.get(z,set()) - {g}) for z in calls))
        buckets[g].append(row)
    scopes = {}
    for scope in ("all","unseen"):
        def tab(data):
            return tally([r for r in data if scope == "all" or r[3]], unchanged)
        scopes[scope] = dict(total=tab(joined), groups=[tab(buckets[k]) for k in sorted(buckets)])
    return scopes


def contrasts(groups):
    n = len(groups)
    ratios = {m:[F(g[m]["net"],g["words"]) for g in groups] for m in METHODS}
    means = {m:str(sum(v)/n) for m,v in ratios.items()}
    differences = {}
    for other in METHODS[1:]:
        delta = [x-y for x,y in zip(ratios["frames"], ratios[other], strict=True)]
        differences[other] = dict(average=str(sum(delta)/n),
                                  omit=[str((sum(delta)-x)/(n-1)) for x in delta])
    positives = sum(v>0 for v in ratios["frames"])
    passed = positives >= 2 and all(min(map(F,[d["average"]]+d["omit"]))>0 for d in differences.values())
    return dict(mean=means, positive_groups=positives, differences=differences, passes=passed)


def main():
    check(sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize)
    check(len(sys.argv) == 3 and sys.argv[1] == "grade" and not (OUT/"grade.json").exists())
    check(OUT.resolve() == OUT and PRIVATE.resolve() == PRIVATE)
    with (PRIVATE/"grade.start").open("xb") as marker:
        marker.write(sys.argv[2].encode("ascii"))
    ready = verify_all(sys.argv[2])
    output = {}
    for name, (meta, written, records) in ready.items():
        # This is the first editorial projection, after both seals verify.
        answers = project(meta, meta[2]["expanded_side"])
        scopes = score(align(written,answers,records))
        scopes["decision"] = contrasts(scopes["all"]["groups"])
        output[name] = scopes
    check(verified(OUT/"seal.json",sys.argv[2])["program"] == pins())
    result = dict(parent=sys.argv[2], collections=output,
                  passes=all(v["decision"]["passes"] for v in output.values()))
    print("aggregate",save(OUT/"grade.json",result,262144),round(time.process_time(),3),"CPU seconds")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        sys.exit("Hold grade. No retry.")
