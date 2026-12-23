"""One-sided historical calibration and mask-only capacity; never loads native signs."""
from collections import Counter,defaultdict
from hashlib import sha256
from math import floor
from xml.etree import ElementTree as ET
import json
import re
import unicodedata

from tools.alcherio_order_opportunity import XML,read_recipes
from tools.cycle_incidence_layout import OUT
from tools.fontenay_opportunities import SRC,clean_xml
from tools.forward_column_controls import KEYS,words,encode

LETTERS=sorted(set().union(*KEYS.values()))


def latin(s):
    # Count only securely recognized letters. Unknown historical characters,
    # including abbreviation marks, cannot manufacture a lower-bound hit.
    s=unicodedata.normalize("NFKD",s.casefold().replace("æ","ae").replace("œ","oe"))
    return s.replace("v","u").replace("j","i")


def reading(e,option):
    if e.tag=="choice":
        arm=e.find(option)
        return reading(arm,option) if arm is not None else "?"
    if e.tag in {"sic","corr","supplied","unclear","damage","gap","del","foreign","note","rdg"}:
        return "?"
    return (e.text or "")+"".join(reading(c,option)+(c.tail or "") for c in e)


def bodies():
    data={}
    for tei in clean_xml(SRC/"Fontenay-w.xml").iter("TEI"):
        body=tei.find(".//body")
        if body is None:continue
        name=body.find(".//pb").get("facs")
        group=name.rsplit("_",1)[0]
        # Hold whole archive cartons, never their individual words.
        part="held" if int.from_bytes(sha256(("incidence/"+group).encode()).digest()[:2],"big")%3==0 else "fit"
        samples={"abbr":[],"expan":[]}
        def visit(node,uncertain=False):
            uncertain=uncertain or node.tag in {"add","del","foreign","unclear","damage","note","rdg","supplied"}
            if node.tag=="w":
                for opt in samples:samples[opt].append("?" if uncertain else latin(reading(node,opt)).strip())
            else:
                for c in node:visit(c,uncertain)
        visit(body)
        data[name]=dict(part=part,group=group,genre="charter",samples=samples)
    recipes=read_recipes(ET.parse(XML).findall(".//OBJECT"),1)
    for name,part,ws in [("Pliny XVI","fit",words("Pliny")),("Alcherio 1-20","fit",
            [latin(w) for recipe in recipes for w in recipe]),("Vitruvius","held",words("Vitruvius"))]:
        data[name]=dict(part=part,group=name,genre="technical",samples=dict(abbr=ws,expan=ws))
    return data


def profiles():
    return {name:dict(part=d["part"],group=d["group"],genre=d["genre"],n=len(d["samples"]["abbr"]),
        rates={o:{l:sum(l in w for w in seq)/len(seq) for l in LETTERS} for o,seq in d["samples"].items()})
        for name,d in bodies().items()}


def assumptions(data):
    # Simultaneous documentary set. Envelope across all fitting documents,
    # rounded down to 1 percentage point. Keep raw minima and strata visible.
    floors={}
    for opt in ("abbr","expan"):
        floors[opt]={}
        for genre in ("charter","technical","either"):
            docs=[d for d in data.values() if d["part"]=="fit" and (genre=="either" or d["genre"]==genre)]
            floors[opt][genre]={l:floor(100*min(d["rates"][opt][l] for d in docs))/100 for l in LETTERS}
    return floors


def feasibility(data,floors,budgets):
    result={}
    for opt in ("abbr","expan"):
        levels=floors[opt]["either"]
        result[opt]={}
        for w in ("IT","ZL"):
            frames=[v[w] for k,v in budgets.items() if k.startswith("validation/") and sum(v[w].values())]
            def floor_upper(rows):
                return sum(r.get("0",0) for r in rows)/sum(sum(r.values()) for r in rows)
            pooled=floor_upper(frames)
            hardest=max(floor_upper(frames[:i]+frames[i+1:]) for i in range(len(frames)))
            result[opt][w]=dict(sheets=len(frames),floor=pooled,max_leave_one_out_floor=hardest,
                capacity={side:{l:round(levels[l]-hardest,6) for l in col} for side,col in KEYS.items()})
    held={}
    for name,d in data.items():
        if d["part"]!="held":continue
        held[name]={}
        for opt in floors:
            for by in ("either",d["genre"]):
                # Identity encoding with unique separators for unknown rows
                # would have no coincidental hits for single sign identifiers.
                # Letter-side diagnostic; conservative TRUE upper uses unknown
                # or unexpanded signs as compatible, evaluated separately.
                held[name][opt+"/"+by]={s:[l for l in col if d["rates"][opt][l]<floors[opt][by][l]]
                    for s,col in KEYS.items()}
    return dict(mask_only=result,held_letter_incidence_below_floor=held)


def known_column_checks(documents, floors):
    """The missing Latin rows have distinct private symbols in this legal completion."""
    checked = {}
    for name, document in documents.items():
        if document["part"] != "held":
            continue
        checked[name] = {}
        for version, sample in document["samples"].items():
            cleaned = ["".join(w.split()) for w in sample]
            unresolved = sum(re.fullmatch("[a-z]+", w) is None for w in cleaned)
            known = Counter(w for w in cleaned if re.fullmatch("[a-z]+", w))
            for side, key in KEYS.items():
                count = Counter()
                for word, frequency in known.items():
                    surface = encode(word, key)
                    for letter, sequence in key.items():
                        count[letter] += frequency * (sequence in surface)
                bounds = {letter:(unresolved + count[letter])/len(sample) for letter in key}
                failed = [l for l in key if bounds[l] < floors[version]["either"][l]]
                checked[name][version+"/"+side] = dict(n=len(sample), unknown=unresolved,
                    upper=bounds, deficits=failed,
                    conservative_deficits=[l for l in failed if (side,l)!=("right","i")])
    return checked


if __name__=="__main__":
    data=profiles();floors=assumptions(data)
    result=feasibility(data,floors,json.loads((OUT/"lengths.json").read_bytes()))
    (OUT/"incidence.json").write_text(json.dumps(dict(profiles=data,floors=floors,
        known_column=known_column_checks(bodies(),floors),**result),separators=(",",":"))+"\n")
    print({opt:floors[opt]["either"] for opt in floors})
    print({s:Counter(d["genre"] for d in data.values() if d["part"]==s) for s in ("fit","held")})
    print({w:(x["floor"],x["max_leave_one_out_floor"]) for w,x in result["mask_only"]["abbr"].items()})
