"""Literal catchword observability with missing edges retained in the denominator."""
from collections import Counter, defaultdict
import re

from src.corpus.author_line_manifest import index_manifest
from src.corpus.ivtff import BASIC_EVA
from src.corpus.train_label_prose import CLOCK, LABEL_TYPES


def page_pairs(split):
    allowed = {}
    for g, spec in split.items():
        if spec["split"] != "train" or not re.fullmatch(r"f[0-9]+",g):
            continue
        n = int(g[1:])
        if 2<=n<=115 and set(spec["pages"]) == {g+"r",g+"v"}:
            allowed[n] = g
    return [(g+"r",g+"v","same_leaf") for n,g in sorted(allowed.items())] + [
        (g+"v",allowed[n+1]+"r","consecutive_numbers") for n,g in sorted(allowed.items())
        if n+1 in allowed]


def unknown():
    return dict(id=None,words=None,first=None,last=None,section=None)


def native_edge(r):
    edge = unknown()
    edge.update(id=r["locus_id"],section=r["effective_variables"].get("I"))
    if r["locus_id"]=="f111r.14":
        return edge
    if (r["locus_type"] not in LABEL_TYPES | {"P0","P1"} or r["invalid_locus"]
        or "linked_fragment" in r["line_analysis_exclusions"]
        or r["alphabet"] not in ("Eva-","EvaT") or r["locator"] not in "@+*"
        or any(flag in r["flags"] for flag in ("drawing_interruption","truncated"))):
        return edge
    if any(c not in ("$","%") and not re.fullmatch(r"@[A-Z]=.",c) and
           not (r["locus_type"] in LABEL_TYPES and CLOCK.fullmatch(c)) for c in r["inline_annotations"]):
        return edge
    seg, bounds = r["segments"], r["boundaries"]
    if seg:
        for key,i in (("first",0),("last",-1)):
            if BASIC_EVA.fullmatch(seg[i]) and "." not in seg[i] and (not bounds or bounds[i]=="certain"):
                edge[key] = seg[i]
    if r["strict_tokens"] and not r["flags"]:
        edge["words"] = list(r["strict_tokens"])
    return edge


def native_edges(rows, split, pairs):
    pages = {p for a,b,_ in pairs for p in (a,b)}
    groups = defaultdict(list)
    for r in rows:
        assert r["split"]=="train" and split[r["folio_group"]]["split"]=="train"
        if r["page"] in pages:
            groups[r["source_id"],r["page"]].append(r)
    out = {}
    for v in ("ZL","IT"):
        edges = {}
        for p in sorted(pages):
            group = groups[v,p]
            if group:
                first = min(group,key=lambda r:r["source_line_start"])
                last = max(group,key=lambda r:r["source_line_end"])
                edges[p] = (native_edge(first),native_edge(last))
            else:
                edges[p] = (unknown(),unknown())
        out[v] = edges
    return out


def control(raw):
    groups = defaultdict(dict)
    for r in index_manifest(raw)["rows"]:
        assert r["id_valid"]
        p, k = map(int,r["id_text"].split("-"))
        assert 1<=p<=73 and k not in groups[p]
        words = r["payload_text"].strip().removeprefix("#").split()
        groups[p][k] = dict(id=r["id_text"],section=None,words=words or None,
                            first=words[0] if words else None,last=words[-1] if words else None)
    assert set(groups)==set(range(1,74))
    result = {p:(rs[min(rs)],rs[max(rs)]) for p,rs in groups.items()}
    pairs = [(p,p+1,("odd" if p%2 else "even")) for p in range(1,73)]
    return result,pairs


def compare(end,start):
    left,right = end["words"],start["words"]
    detached = None
    if left is not None and right is not None:
        detached = len(left)<=len(right) and left==right[:len(left)]
    elif end["first"] and start["first"] and end["first"]!=start["first"]:
        detached = False
    last = None if end["last"] is None or start["first"] is None else end["last"]==start["first"]
    abridged = None
    if left is not None and start["first"] is not None:
        abridged = len(left)==1 and len(left[0])>=3 and start["first"].startswith(left[0])
    return dict(detached=detached, last=last, either=True if True in (detached,last) else
                None if None in (detached,last) else False, prefix=abridged)


def summarize(obs):
    return {rule:dict(yes=sum(r[rule] is True for r in obs),
                      no=sum(r[rule] is False for r in obs),unknown=sum(r[rule] is None for r in obs))
            for rule in ("detached","last","either","prefix")}


def measure(edges, pairs, audit):
    out = {}
    for kind in sorted({t for _,_,t in pairs}):
        chosen = [(a,b) for a,b,t in pairs if t==kind]
        events = []
        for a,b in chosen:
            end,start = edges[a][1],edges[b][0]
            event = compare(end,start)
            # Match the target's original illustration section and keep all admissible other starts.
            candidates = [y for _,y in chosen if y!=b and edges[y][0]["section"]==start["section"]]
            foils = [compare(end,edges[y][0]) for y in candidates]
            scores = [s["either"] for s in foils if s["either"] is not None]
            events.append(dict(a=a,b=b,end=end,start=start,observed=event,
                               alternatives=len(candidates),known_foils=len(scores),foil_hits=sum(scores)))
            if audit and end["words"] is not None and start["words"] is not None:
                words = end["words"]
                tail = start["words"]
                check = len(words)<=len(tail) and all(words[i]==tail[i] for i in range(len(words)))
                assert event["detached"]==check and event["last"]==(words[-1]==tail[0])
        matched = [r for r in events if r["observed"]["either"] is not None and r["known_foils"]>=2]
        gain = (sum(float(r["observed"]["either"])-r["foil_hits"]/r["known_foils"] for r in matched)
                /len(matched) if matched else None)
        out[kind] = dict(events=events,counts=summarize([x["observed"] for x in events]),
                         competitive=len(matched),excess=gain)
    return out


def envelope(left,right):
    out = {}
    for kind,l in left.items():
        events = []
        for x,y in zip(l["events"],right[kind]["events"],strict=True):
            assert (x["a"],x["b"])==(y["a"],y["b"])
            # Conservative over the two available readings; disagreement cannot become a sure event.
            u,v = x["observed"]["either"],y["observed"]["either"]
            same_loci = all(x[name]["id"]==y[name]["id"] and x[name]["id"] is not None
                            for name in ("end","start"))
            events.append(dict(a=x["a"],b=x["b"],low=int(same_loci and u is True and v is True),
                               high=int(not (same_loci and u is False and v is False))))
        out[kind] = dict(n=len(events),lower=sum(e["low"] for e in events),
                         upper=sum(e["high"] for e in events),events=events)
    return out
