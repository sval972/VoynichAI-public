"""Source-side opportunity counts. Do not test an association on held charter words."""
from collections import Counter,defaultdict
from pathlib import Path
from xml.etree import ElementTree as ET
import json
import re
from itertools import combinations

SRC=Path("literature/sources/fontenay")
OUT=Path("results/feasibility/fontenay")
ID="{http://www.w3.org/XML/1998/namespace}id"

def clean_xml(path):
    tree=ET.parse(path)
    for el in tree.iter():
        el.tag=el.tag.split("}")[-1]
    return tree

def text(e):
    return " ".join(" ".join(e.itertext()).split()) if e is not None else ""

def expanded(e):
    if e.tag=="choice":
        exp=e.find("expan")
        if exp is None:
            return "?"
        return expanded(exp)
    parts=[e.text or ""]
    for c in e:
        parts.extend([expanded(c),c.tail or ""])
    # Whitespace used to pretty-print XML does not separate spans of one w.
    return "".join(x.strip() if "\n" in x else x for x in parts)

def admission(tei, return_words=False):
    body=tei.find(".//body")
    page=body.find(".//pb").get("facs")
    lines=defaultdict(list)
    stint=0
    line=0
    split=0
    def walk(e,bad=False):
        nonlocal line,stint,split
        if e.tag=="lb":
            line+=1
        if e.tag=="handShift":
            stint+=1
        bad |= e.tag in {"add","del","supplied","unclear","damage","gap","rdg","note"}
        if e.tag=="w":
            div=any(c.tag=="lb" or c.get("type")=="wp" for c in e.iter())
            split+=div
            exp=expanded(e)
            eligible=(not bad and not div and exp and "?" not in exp and
                      not re.search(r"\s", exp) and not any(c.tag in {
                      "add","del","supplied","unclear","damage","gap","sic","corr"} for c in e.iter()))
            lines[line].append((e.get(ID),stint,exp,e.find(".//abbr") is not None,bool(eligible)))
            # Divided words occupy a position on the following line too.
            for c in e.iter("lb"):
                line+=1
                lines[line].append((None,stint,"",False,False))
            return
        for c in e:
            walk(c,bad)
    walk(body)
    groups=defaultdict(list)
    for n,words in lines.items():
        for j,(idx,hand,x,status,ok) in enumerate(words):
            if ok:
                role="final" if j==len(words)-1 else ("initial" if j==0 else "interior")
                groups[hand,x].append((n,role,idx,status,j,len(words)-j-1))
    def options(rows):
        # Tight local opportunity only. A separate full occurrence supplies
        # customary width without using a member of the pair to define it.
        return [(a,b) for a,b in combinations(rows,2) if a[3]!=b[3] and
                a[1]==b[1] and a[1]!="initial" and 1<=abs(a[0]-b[0])<=2 and
                any(not c[3] and c[0] not in (a[0],b[0]) for c in rows)]
    matched={k:v for k,v in groups.items() if {a[3] for a in v}=={True,False}}
    if return_words:
        return groups
    pairs=[(a[1],a[2],b[2]) for rows in matched.values() for a,b in options(rows)]
    support=Counter()
    for rows in matched.values():
        for a,b in options(rows):
            support["nearby_same_ordinal"]+=a[4]==b[4]
            support["nearby_same_distance_from_end"]+=a[5]==b[5]
            support["nearby_both_penultimate"]+=a[5]==b[5]==1
        for a,b in combinations(rows,2):
            if a[3]==b[3] or a[0]==b[0]:
                continue
            if a[1]==b[1]=="final":
                support["all_final_pairs"]+=1
                near=abs(a[0]-b[0])<=2
                support["local_final_pairs"]+=near
                support["final_with_width"]+=any(not c[3] and c[0] not in (a[0],b[0]) for c in rows)
            if {a[1],b[1]}=={"initial","final"}:
                support["initial_final_role_switch"]+=1
    return (page,dict(lines=line,w=sum(len(v) for v in groups.values()),split=split,
                    hand_shifts=stint,hand=text(tei.find(".//handDesc")),
                    layout=text(tei.find(".//layoutDesc")),mixed=len(matched),
                    additional_support=dict(support),pair_roles=dict(Counter(p[0] for p in pairs))),pairs)

if __name__=="__main__":
    records={}
    for t in clean_xml(SRC/"Fontenay-w.xml").iter("TEI"):
        if t.find(".//body") is not None:
            p,r,_=admission(t)
            assert p not in records
            records[p]=r
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/"opportunities.json").write_text(json.dumps(records,indent=2,ensure_ascii=False)+"\n",encoding="utf8")
    print(len(records),sum(r["mixed"]>0 for r in records.values()),sum(r["mixed"] for r in records.values()))
    print(Counter({role:sum(r["pair_roles"].get(role,0) for r in records.values()) for role in ("final","interior")}))
    print([(k,r["mixed"],r["pair_roles"]) for k,r in records.items() if "107_0016" in k or "110_0010" in k])
