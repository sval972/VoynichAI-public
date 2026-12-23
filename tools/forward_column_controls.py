"""Known-source whole-word calibration. No native text reader."""
from collections import Counter
from hashlib import sha256
from html import unescape
from pathlib import Path
from xml.etree import ElementTree as ET
import json
import math
import random
import re
import sys
import unicodedata

from tools.f1r_column_admission import COLUMNS, SIGNS, units
from tools.f1r_table_inventory import inventory

OUT = Path("results/feasibility/forward_columns")
NEW = Path("literature/raw/ENTRY_AND_COLUMN_20261201")
HIST = Path("literature/raw/RECURRENCE_HISTORIES")
KEYS = {s: dict(zip(letters,("in" if c=="I" else c for c in SIGNS),strict=True))
        for s,letters in COLUMNS.items()}
WIDTH = 512


def tokens(text):
    text=unicodedata.normalize("NFD",text.lower().replace("æ","ae").replace("œ","oe"))
    text="".join(c for c in text if not unicodedata.combining(c))
    return re.findall("[a-z]+",text.replace("v","u").replace("j","i"))


def checked(path,expected):
    raw=path.read_bytes()
    if sha256(raw).hexdigest()!=expected:
        raise ValueError(path)
    return raw


def words(name):
    if name in ("Virgil","Pliny","Dante"):
        filename={"Virgil":"pg227.txt","Pliny":"nathist_book16.txt","Dante":"divina_commedia.txt"}[name]
        # These campaign inputs additionally fold k/c and w/uu in their shared reader.
        # Use the verified source lines directly to avoid extra substitutions.
        from src.statistics.campaign_generators import known_lines
        if name=="Virgil":
            from src.statistics.campaign_generators import ROOT
            rec=next(r for r in json.loads((ROOT/"results/E2359/admission/independent_works.json").read_bytes()) if r["file"]==filename)
            lines=checked(ROOT/"data/raw/campaign_known_inputs"/filename,rec["sha256"]).decode("utf-8-sig").splitlines()[46:10409]
            lines=[s for s in lines if not re.fullmatch(r"\s*(?:AENEIDOS|LIBER\s+[MDCLXVI]+\.?)\s*",s,re.I)]
        else:
            lines=[s for _,s in known_lines(filename)]
        return tokens(" ".join(lines))
    if name=="Aquinas":
        path=Path("results/preparation/20261123_ittb/train2/body.bin")
        raw=checked(path,"219ab53807a4a02c97bc1851af2fd83ab514ddbfbc1274dfa75e6cc543cd4c7e")
        return [w for line in raw.decode().splitlines() if (c:=line.split("\t"))[0].isdigit()
                and len(c)==10 for w in tokens(c[1])]
    if name=="Vitruvius":
        rec=next(r for r in json.loads((NEW/"receipt.json").read_bytes()) if r["file"]=="vitruvius.xml")
        body=ET.fromstring(checked(NEW/rec["file"],rec["sha256"])).find(".//{*}body")
        def content(node):
            if node.tag.split("}")[-1] in {"head","note","quote","foreign","del","gap"}:
                return " "
            return (node.text or "")+"".join(content(c)+(c.tail or "") for c in node)
        return tokens(" ".join(content(p) for p in body.iterfind(".//{*}p")))
    rec=next(r for r in json.loads((HIST/"receipt.json").read_bytes()) if r["author"]==name)
    html=checked(HIST/(name+".html"),rec["sha256"]).decode()
    main=html.split('id="mw-content-text"',1)[1].split('class="printfooter"',1)[0]
    main=re.sub(r"<(table|sup|blockquote|ul|ol)\b[^>]*>.*?</\1>"," ",main,flags=re.S|re.I)
    paras=[unescape(re.sub("<[^>]+>","",p)) for p in re.findall(r"<p(?:\s[^>]*)?>(.*?)</p>",main,re.S)]
    return tokens(" ".join([p for p in paras if len(p.split())>=20][2:-2]))


def encode(w,key):
    # Give every missing row a distinct opaque sign. This is a favorable
    # completion for recognition: unassigned letters cannot mimic a forced word.
    return "".join(key.get(c,chr(0xe000+ord(c))) for c in w)


def training():
    verified=inventory()
    for latin,sign in KEYS["left"].items():
        assert verified[latin][0][0]==sign
    counts=[Counter(words(n)) for n in ("Virgil","Pliny","Aquinas")]
    model={}
    for side,key in KEYS.items():
        model[side]={}
        for w in sorted(set.union(*(set(c) for c in counts))):
            if not set(w)<=key.keys():
                continue
            rates=[c[w]/c.total() for c in counts]
            if sum(rates)/3>=.001 and sum(x>0 for x in rates)>=2:
                model[side][w]=sum(rates)/3
    return model


def blocks(text):
    n=len(text)//WIDTH
    k=min(n,8)
    return [text[j*WIDTH:(j+1)*WIDTH] for j in [(2*i+1)*n//(2*k) for i in range(k)]]


def estimates(encoded,model):
    ct=Counter(encoded)
    result={}
    for side,key in KEYS.items():
        result[side]={w:(math.sqrt(ct[encode(w,key)]/len(encoded)/p)-1)**2
                      for w,p in model[side].items()}
    return result


def score(errors,model,side):
    other=next(s for s in KEYS if s!=side)
    def mean(vals): return sum(vals)/len(vals) if vals else math.inf
    rival=mean(list(errors[other].values()))
    losses=errors[side]
    # Pass the full profile and every one-word omission, including its most
    # frequent word. A singleton after omission cannot support a joint profile.
    if len(losses)<3: return math.inf
    worst=max([mean(list(losses.values()))]+[mean([v for k,v in losses.items() if k!=omit]) for omit in losses])
    return worst if worst<rival else math.inf


def spelling_keys(side):
    key=KEYS[side]
    wrong=key.copy()
    # Change the common Latin opening letters but retain all terminal s/t values.
    a,b=("a","e") if side=="left" else ("q","d")
    wrong[a],wrong[b]=wrong[b],wrong[a]
    return wrong


def run(names,model,threshold=None):
    trials=[]
    for name in names:
        text=words(name)
        for i,block in enumerate(blocks(text)):
            for side,key in KEYS.items():
                for mode in ("true","near","invented"):
                    chosen=spelling_keys(side) if mode=="near" else key
                    rendered=[encode(w,chosen) for w in block]
                    if mode=="invented":
                        # Sample iid whole forms from this book's independent
                        # adjacent block where possible. Order/burst are destroyed.
                        neighbors=blocks(text)
                        donor=neighbors[(i+1)%len(neighbors)]
                        rng=random.Random(f"whole-form/{name}/{i}")
                        rendered=[encode(rng.choice(donor),chosen) for _ in block]
                    errors=estimates(rendered,model)
                    best={s:score(errors,model,s) for s in KEYS}
                    pick=min(best,key=best.get)
                    trials.append(dict(work=name,block=i,side=side,mode=mode,
                        best=pick if best[pick]<math.inf else None,
                        loss=best[pick] if best[pick]<math.inf else None,
                        top_only=min(KEYS,key=lambda s:errors[s][max(model[s],key=model[s].get)]),
                        accepted=pick if threshold is not None and best[pick]<=threshold else None))
    return trials


if __name__=="__main__":
    OUT.mkdir(parents=True,exist_ok=True)
    if sys.argv[1]=="fit":
        model=training()
        rows=run(("Livy","Sallust"),model)
        true=[r for r in rows if r["mode"]=="true"]
        # Least permissive cutoff reaching 80% of all positive development
        # blocks per arm. If unattainable, describe failures at the widest
        # finite development cutoff and keep this as calibration only.
        cut=0
        feasible=True
        for s in KEYS:
            subset=[r for r in true if r["side"]==s]
            valid=sorted(r["loss"] for r in subset if r["best"]==s)
            need=math.ceil(.8*len(subset))
            feasible &= len(valid)>=need
            cut=max(cut,valid[min(need,len(valid))-1] if valid else 0)
        (OUT/"development.json").write_text(json.dumps(dict(model=model,cut=cut,
           feasible=feasible,rows=rows),indent=1)+"\n")
        print(model,cut,feasible)
    elif sys.argv[1]=="challenge":
        fit=json.loads((OUT/"development.json").read_bytes())
        rows=run(("Vitruvius","Caesar","Tacitus","Dante","Machiavelli","Guicciardini"),fit["model"],fit["cut"])
        (OUT/"challenges.json").write_text(json.dumps(rows,indent=1)+"\n")
        for name in dict.fromkeys(r["work"] for r in rows):
            print(name,[(s,m,dict(Counter(r["accepted"] for r in rows if (r["work"],r["side"],r["mode"])==(name,s,m))))
                        for s in KEYS for m in ("true","near","invented")])
