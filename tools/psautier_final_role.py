"""Held-verse comparison of final and genuinely interior graphic words in Psalm 101."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, product
from statistics import mean
import json
import re
from pathlib import Path
from tools.psautier_room_inventory import INPUT, ID, clean_xml, expanded

BAD = {"note","supplied","unclear","gap","del","add","surplus","title","figure","sic","corr","damage"}
OUT = Path("results/feasibility/psautier_final_role.json")


def extract(doc):
    zones = {z.get(ID):z for z in doc.iter("zone")}
    lines,verses,complete = [],defaultdict(list),set()
    verse = None
    duplicates = set()
    def visit(node, uncertain=False):
        nonlocal verse
        uncertain |= node.tag in BAD
        if node.tag=="milestone" and node.get("unit")=="vers":
            match = re.fullmatch(r"101:(\d+)",node.get("n",""))
            nxt = int(match[1]) if match else None
            if verse is not None and nxt==verse+1:
                complete.add(verse)
            verse = nxt
            if verse in verses:
                duplicates.add(verse)
        if node.tag=="lb":
            lines.append((node.get("facs","").lstrip("#"),[]))
        if node.tag=="w":
            children = list(node.iter())
            choices = list(node.iter("choice"))
            paired = all(len(c.findall("abbr"))==len(c.findall("expan"))==1 for c in choices)
            paired &= sum(e.tag=="abbr" for e in children)==sum(e.tag=="expan" for e in children)==len(choices)
            value = expanded(node).strip().casefold()
            bad = uncertain or not value or "?" in value or any(e.tag in BAD|{"lb"} for e in children)
            row = dict(value=value,bad=bad,changed=int(bool(choices)) if paired else None,
                       ref=node.get("facs","").lstrip("#"),role=None)
            if verse is not None:
                verses[verse].append(row)
            if lines:
                lines[-1][1].append(row)
            for lb in node.iter("lb"):
                visit(lb)
                lines[-1][1].append(row)
            return
        for child in node:
            visit(child,uncertain)
    visit(doc.find(".//body"))
    for line,rows in lines[:-1]:
        z = zones.get(line)
        if z is None or z.get("type")!="line":
            continue
        wz = [sub for sub in z if sub.get("type")=="word"]
        if [w.get(ID) for w in wz] != [row["ref"] for row in rows]:
            continue
        for i,(row,word) in enumerate(zip(rows,wz)):
            if (all(word.get(a) for a in ("ulx","lrx","uly","lry"))
                and int(word.get("lrx"))>int(word.get("ulx")) and int(word.get("lry"))>int(word.get("uly"))
                and not row["bad"]):
                row["role"] = "final" if i+1==len(rows) else "first" if i==0 else "interior"
    return {v:rows for v,rows in verses.items() if v in complete-duplicates
            and all(not r["bad"] for r in rows)}


def signature(rows):
    return tuple(r["value"] for r in rows)


def statistic(groups):
    directions = []
    for rows in groups.values():
        sides = [[r[5]-r[6] for r in rows if r[4]==side] for side in (0,1)]
        if all(sides):
            directions.append(mean(mean(s) for s in sides))
    return mean(directions) if directions else None


def opportunities(data, parity):
    groups = {}
    for a,b in combinations([i for i in range(len(data)) if i%4],2):
        rows = []
        for v in sorted(data[a].keys() & data[b].keys()):
            x,y = data[a][v],data[b][v]
            if v%2!=parity or signature(x)!=signature(y):
                continue
            for k,(u,w) in enumerate(zip(x[:-1],y[:-1])):
                if {u["role"],w["role"]}!={"final","interior"} or None in (u["changed"],w["changed"]):
                    continue
                s = int(w["role"]=="final")
                e,j = (w,u) if s else (u,w)
                rows.append((v,k,(a,b)[s],(b,a)[s],s,e["changed"],j["changed"]))
        if {r[4] for r in rows}=={0,1}:
            groups[a,b] = rows
    return groups


def run():
    digest = sha256(INPUT.read_bytes()).hexdigest()
    assert digest=="dcbcf33bded31d30efbd5b15b6c898e9f6f999ccbbc9007f059eb0c31e7d1e64"
    data = [extract(d) for d in clean_xml(INPUT).iter("TEI") if d.find(".//body") is not None]
    fit,held = (opportunities(data,p) for p in (1,0))
    delta = statistic(fit)
    copy,word = defaultdict(list),defaultdict(list)
    for i,vs in enumerate(data):
        for v,words in vs.items():
            if v%2:
                for r in words[:-1]:
                    if r["role"] in ("final","interior") and r["changed"] is not None:
                        copy[i].append(r["changed"])
                        word[r["value"]].append(r["changed"])
    def smooth(xs):
        return (1+sum(xs))/(2+len(xs))
    fallback = smooth(sum(copy.values(),[]))
    def predict(i,v,k,sign):
        val = data[i][v][k]["value"]
        pword = smooth(word[val]) if val in word else fallback
        refs = [vs[v][k]["changed"] for j,vs in enumerate(data) if j%4==0 and v in vs and
                signature(vs[v])==signature(data[i][v]) and vs[v][k]["changed"] is not None
                and vs[v][k]["role"] in ("final","interior")]
        plocus = (smooth(refs)+pword)/2 if refs else pword
        pc = smooth(copy[i]) if copy[i] else fallback
        blind = (pc+plocus)/2
        return [pc,plocus,blind,max(0,min(1,blind+sign*delta/2))]
    flat = sum(held.values(),[])
    losses = [[] for _ in range(4)]
    counts = Counter()
    for v,k,i,j,_,a,b in flat:
        counts[f"{a}{b}"] += 1
        for doc,sign,y in ((i,1,a),(j,-1,b)):
            for xs,p in zip(losses,predict(doc,v,k,sign)):
                xs.append((p-y)**2)
    chosen = {}
    used = set()
    def key(pair):
        rows = held[pair]
        return (-min(sum(r[4]==s for r in rows) for s in (0,1)),-len(rows),pair)
    for pair in sorted(held,key=key):
        if used.isdisjoint(pair):
            chosen[pair] = held[pair]
            used.update(pair)
    parts = [statistic({p:rs}) for p,rs in chosen.items()]
    null = [mean(x*s for x,s in zip(parts,signs)) for signs in product([-1,1],repeat=len(parts))]
    dvs = sorted({r[0] for r in flat})
    return dict(source_sha256=digest,matched_verses_by_copy=[sorted(vs) for vs in data],
        train=dict(pairs=len(fit),switches=sum(map(len,fit.values())),delta=delta),
        held=dict(pairs=len(held),witnesses=len(set(sum((list(p) for p in held),[]))),verses=dvs,
        loci=len({r[:2] for r in flat}),switches=len(flat),counts=counts,delta=statistic(held),
        physical_words=len({(r[0],r[1],i) for r in flat for i in r[2:4]}),
        brier=list(map(mean,losses)),disjoint=[dict(pair=p,n=len(rs),delta=statistic({p:rs})) for p,rs in chosen.items()],
        disjoint_delta=mean(parts),null_ge=sum(x>=mean(parts)-1e-14 for x in null),null_n=len(null),
        omitted_verse={v:statistic({p:[r for r in rs if r[0]!=v] for p,rs in held.items()}) for v in dvs},
        per_pair=[dict(pair=p,n=len(rs),by_direction=[sum(r[4]==s for r in rs) for s in (0,1)],delta=statistic({p:rs})) for p,rs in held.items()]))
if __name__=="__main__":
    result = run()
    OUT.write_text(json.dumps(result,indent=2))
    print(result["train"],{k:v for k,v in result["held"].items() if k!="per_pair"})
