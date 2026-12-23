"""Outcome-blind physical support for Psalm 101. Never compare abbreviation choice to room."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import json
from tools.fontenay_opportunities import ID, clean_xml, expanded

INPUT = Path("tmp/psautier-room/PsautierIMS-w-merged.xml")
OUTPUT = Path("results/feasibility/psautier_room_inventory.json")


def inventory(doc):
    z = {x.get(ID):x for x in doc.iter("zone")}
    c = Counter()
    for col in doc.iter("zone"):
        if col.get("type") == "column":
            right = [int(x.get("lrx")) for x in col if x.get("type")=="line" and x.get("lrx")]
            if right and col.get("lrx"):
                c["columns_with_bounds"] += 1
                c["column_equals_max_line_right"] += int(col.get("lrx")) == max(right)
    verses, lines, full_refs = defaultdict(list), defaultdict(list), defaultdict(set)
    verse, line = None, None
    def walk(e, bad=False):
        nonlocal verse, line
        bad |= e.tag in {"note","supplied","unclear","gap","del","add","surplus","title","figure","sic","corr"}
        if e.tag=="milestone" and e.get("unit")=="vers":
            verse=e.get("n")
        if e.tag=="lb":
            line=e.get(ID)
        if e.tag=="w":
            c["words"]+=1
            ref=z.get((e.get("facs") or "").lstrip("#"))
            good_box=ref is not None and ref.get("type")=="word" and all(ref.get(a) for a in ("ulx","lrx","uly","lry")) and int(ref.get("lrx"))>int(ref.get("ulx")) and int(ref.get("lry"))>int(ref.get("uly"))
            c["single_box"]+=good_box
            value=expanded(e).strip().casefold()
            ambiguous=bad or not value or "?" in value or any(x.tag in {"note","supplied","unclear","gap","del","add","surplus","sic","corr","lb"} for x in e.iter())
            token=(line,value,good_box,ambiguous,len(lines[line]))
            if verse:
                verses[verse].append(token)
            lines[line].append(token)
            if not ambiguous and good_box and e.find(".//abbr") is None:
                full_refs[value].add(line)
            for lb in e.iter("lb"):
                line=lb.get(ID)
                lines[line].append(token)
            return
        if not (e.tag in {"expan","abbr"}):
            for child in e:
                walk(child,bad)
    walk(doc.find(".//body"))
    return verses,full_refs,c


def main():
    digest=sha256(INPUT.read_bytes()).hexdigest()
    assert digest=="dcbcf33bded31d30efbd5b15b6c898e9f6f999ccbbc9007f059eb0c31e7d1e64"
    docs=[d for d in clean_xml(INPUT).iter("TEI") if d.find(".//body") is not None]
    roster,counts,prepared=[],Counter(),[]
    for d in docs:
        verses,refs,c=inventory(d)
        prepared.append((verses,refs))
        counts.update(c)
        date=d.find(".//date")
        roster.append(dict(shelfmark=" / ".join("".join(x.itertext()).strip() for tag in ("settlement","repository","idno") for x in d.findall(".//msIdentifier/"+tag)),date=[date.get("notBefore"),date.get("notAfter")],**c))
    pairs=[]
    for i,j in combinations(range(len(docs)),2):
        va,ra=prepared[i]
        vb,rb=prepared[j]
        p=Counter()
        for v in va.keys() & vb.keys():
            a,b=va[v],vb[v]
            if [x[1] for x in a]!=[x[1] for x in b] or any(x[3] for x in a+b):
                p["unaligned_or_uncertain_verse"]+=1
                continue
            for x,y in zip(a,b,strict=True):
                p["aligned_positions"]+=1
                if not (x[2] and y[2]) or (x[4]==0)==(y[4]==0):
                    continue
                side="a_initial" if x[4]==0 else "b_initial"
                p[side]+=1
                if (ra[x[1]]-{x[0]}) and (rb[y[1]]-{y[0]}):
                    p[side+"_other_full_box"]+=1
        pairs.append(dict(i=i,j=j,**p))
    out=dict(input_sha256=digest,totals=counts,witnesses=roster,pairs=pairs,
             reciprocal_start=sum(bool(p.get("a_initial") and p.get("b_initial")) for p in pairs),
             reciprocal_start_with_width_opportunity=sum(bool(p.get("a_initial_other_full_box") and p.get("b_initial_other_full_box")) for p in pairs))
    OUTPUT.write_text(json.dumps(out,sort_keys=True,indent=2,ensure_ascii=True)+"\n")
    print(counts,len(pairs),out["reciprocal_start"],out["reciprocal_start_with_width_opportunity"])
    print({k:sum(p.get(k,0) for p in pairs) for k in ("aligned_positions","unaligned_or_uncertain_verse","a_initial","b_initial")})
    print(roster[:2],pairs[0])


if __name__=="__main__":
    main()
