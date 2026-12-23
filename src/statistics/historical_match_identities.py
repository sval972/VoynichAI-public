"""Certify expanded identity over every longest admissible written alignment."""
from collections import Counter, defaultdict
from itertools import pairwise
import json

from src.statistics.adjacent_line_inheritance import near

PANELS = ("all_exact", "all_near", "marked_exact", "marked_near")


def identity_range(edges, n, audit):
    if audit:
        # A single additional match outweighs every identity point in the line.
        scale = min(len(edges), n) + 1
        scores = []
        for want_equal in (True, False):
            prev = [0] * (n+1)
            for row in reversed(edges):
                dp = [0] * (n+1)
                for j in reversed(range(n)):
                    dp[j] = max(dp[j+1], prev[j])
                    if row[j] is not None:
                        dp[j] = max(dp[j], prev[j+1]+scale+int(row[j]==want_equal))
                prev = dp
            scores.append(divmod(prev[0], scale))
        (size, high), (check, unequal) = scores
        assert size == check
        return size, size-unequal, high
    prev = [(0,0,0)] * (n+1)
    for row in edges:
        dp = [(0,0,0)]
        for j, same in enumerate(row):
            options = [prev[j+1], dp[-1]]
            if same is not None:
                length, low, high = prev[j]
                options.append((length+1, low+same, high+same))
            best = max(v[0] for v in options)
            dp.append((best,min(v[1] for v in options if v[0]==best),
                             max(v[2] for v in options if v[0]==best)))
        prev = dp
    return prev[-1]


def project(stream, audit):
    pages = defaultdict(dict)
    statuses = Counter()
    seen = set()
    previous = -1
    for raw in stream:
        r = json.loads(raw)
        rid = r["record_id"]
        assert rid not in seen and r["byte_start"] > previous
        seen.add(rid)
        previous = r["byte_start"]
        page, line = r["page_event_path"], r["line_event_path"]
        status = r["status"]
        statuses[status] += 1
        if not page or not line:
            assert status == "excluded" and r["reason"]
            continue
        words = pages[page].setdefault(line, [])
        if status == "excluded":
            assert r["reason"]
            words.append(None)
            continue
        assert status == "accepted"
        spans, chunks = r["spans"], r["outside_chunks"]
        assert len(chunks) == len(spans)+1
        for k in ("facs","dipl"):
            parts = [s[k]["text"] for s in spans]
            assert all(parts)
            if audit:
                combined = chunks[-1]
                for chunk, part in reversed(list(zip(chunks[:-1],parts))):
                    combined = chunk+part+combined
            else:
                combined = chunks[0]+"".join(part+c for part,c in zip(parts,chunks[1:]))
            assert combined == r[k] and combined
        marked = r["class"] == "marked_changed"
        assert r["class"] in ("unchanged","marked_changed")
        assert marked == bool(spans) == (r["facs"]!=r["dipl"])
        statuses[r["class"]] += 1
        words.append((r["facs"],r["dipl"],marked))
    return pages, statuses


def page_result(lines, audit):
    events = list(lines.values())
    total = {panel:[0,0,0] for panel in PANELS}
    coverage = Counter(line_events=len(events), paired=len(events)//2)
    for donor,target in zip(events[::2],events[1::2]):
        if None in donor or None in target:
            coverage["excluded_record"] += 1
            continue
        if min(len(donor),len(target)) < 5:
            coverage["short"] += 1
            continue
        coverage["eligible"] += 1
        donor,target=donor[1:],target[1:]
        coverage["targets"]+=len(target)
        for panel in PANELS:
            marked,exact=panel.startswith("marked"),panel.endswith("exact")
            def link(x,y):
                if marked and not(x[2] or y[2]):
                    return None
                if x[0]==y[0]:
                    return x[1]==y[1] if exact else None
                return x[1]==y[1] if not exact and near(x[0],y[0]) else None
            edges = [[link(x,y) for y in target] for x in donor]
            result = identity_range(edges,len(target),audit)
            total[panel]=[a+b for a,b in zip(total[panel],result)]
    return dict(coverage=dict(coverage), panels=total)


def summarize(pages):
    result={}
    for panel in PANELS:
        records=[v["panels"][panel] for v in pages.values()]
        mass,low,high=map(sum,zip(*records))
        bounds=[(low/mass,high/mass)] if mass else []
        bounds.extend(((low-l)/(mass-n),(high-h)/(mass-n)) for n,l,h in records if mass>n)
        groups=sum(n>0 for n,_,_ in records)
        result[panel]=dict(links=mass,minimum=low,maximum=high,pages=groups,
                           omission_lower=min((a for a,b in bounds),default=None),
                           omission_upper=max((b for a,b in bounds),default=None),
                           support=groups>=12 and mass>=100)
    for prefix in ("all","marked"):
        a,b=(result[prefix+"_"+kind] for kind in ("exact","near"))
        result[prefix+"_separation"]=bool(a["support"] and b["support"] and
                                          a["omission_lower"]>.9 and b["omission_upper"]<.5)
    return result
