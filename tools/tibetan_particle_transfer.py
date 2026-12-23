"""Exposed OTDO line-preserving historical control. The matcher never receives the target."""
from collections import Counter,defaultdict
from hashlib import sha256
from html import unescape
from pathlib import Path
import json,random,re

RAW=Path("literature/raw/MARGIN_COLUMN")
OUT=Path("results/preparation/tibetan_particle_transfer")
PINS={1287:"20966cd82bc6d9f44930e262f3a14c4d4221c78222c3ab9d40fc654d7f1e7545",
      1288:"b67173cf9bafe4785481f8694cee44494dc446b692e8b0d9a13cfd66c15f2a96"}
FORMS=("gi","gyi","kyi")
FIELDS=("coda","penult","position","majority")

def plain(w):
    return w.replace("I","i") if re.fullmatch("[a-zI']+",w) else None

def segments(html):
    html=re.sub(r'<span class="tooltip">.*?<span class="tooltip-content">.*?</span>\s*</span>',"!",html,flags=re.S)
    html=re.sub(r'<span class="line-through">.*?</span>',"!",html,flags=re.S)
    html=html.replace('<span class="verm">','').replace('</span>','')
    assert "<" not in html
    return re.sub(r"\[[^\]]*\]|\([^)]*\)","!",unescape(html)).split()

def source(d):
    raw=(RAW/f"otdo_Pt_{d}.html").read_bytes()
    assert sha256(raw).hexdigest()==PINS[d]
    body=raw.decode().split('class="textBody1">',1)[1].split("</div>",1)[0]
    rows=re.findall(r'\((\d+)\)\s*</span>(.*?)<br\b',body,re.S)
    assert [int(i) for i,_ in rows]==list(range(1,1+(536 if d==1287 else 52)))
    inventory=Counter()
    cases=[]
    for i,rawline in rows:
        slots=segments(rawline)
        normalized=[plain(w) for w in slots]
        for j,w in enumerate(normalized):
            if w is None:
                inventory["masked_or_punctuation"]+=1
                inventory["explicit_mask_placeholders"]+=slots[j].count("!")
                continue
            surface=w.removesuffix("s")
            if surface not in FORMS:
                if any(w.endswith(f) for a in FORMS for f in (a,a+"s")):
                    inventory["possible_fused_suffix_strings"]+=1
                continue
            inventory[w]+=1
            i0=int(i)
            block=(i0-1)//67+1
            arm="hold" if d==1288 or block%2==0 else "fit"
            if (arm=="hold")!=w.endswith("s"):continue
            head=normalized[j-1] if j else None
            units=re.findall("tsh|kh|ch|th|ph|ng|ny|ts|dz|zh|sh|.",head or "")
            context=None
            if j>=3 and j+2<len(slots):
                surroundings=normalized[j-3:j-1]+normalized[j+1:j+3]
                if all(surroundings):context=tuple(surroundings)
            cases.append(dict(doc=d,line=i0,index=j,block=block,arm=arm,head=head,context=context,
                              coda=units[-1] if units else None,penult=units[-2] if len(units)>1 else None,
                              position=0 if j<=4 else 1 if j<=12 else 2,majority=1,truth=surface,
                              reverse="I" in slots[j]))
    return inventory,cases

def mode(c):
    top=c.most_common(2)
    return top[0][0] if top and (len(top)==1 or top[0][1]>top[1][1]) else None

def run():
    sources={d:source(d) for d in PINS}
    events=[r for _,rows in sources.values() for r in rows]
    held=[r for r in events if r["arm"]=="hold"]
    heads={r["head"] for r in held if r["head"]}
    formulae={r["context"] for r in held if r["context"]}
    fit=[r for r in events if r["arm"]=="fit"]
    train=[r for r in fit if r["head"] and r["head"] not in heads and r["context"] not in formulae]
    models={f:defaultdict(Counter) for f in FIELDS}
    for r in train:
        for f in FIELDS:
            if r[f] is not None:models[f][r[f]][r["truth"]]+=1
    def predict(coda,penult,position,majority):
        info=dict(coda=coda,penult=penult,position=position,majority=majority)
        return {f:mode(models[f].get(info[f],Counter())) if coda is not None else None for f in FIELDS}
    calls=[dict(doc=r["doc"],line=r["line"],index=r["index"],
                **predict(*(r[f] for f in FIELDS))) for r in held]
    OUT.mkdir(exist_ok=True,parents=True)
    pred=OUT/"calls.json"
    encoded=(json.dumps(calls,sort_keys=True,indent=1)+"\n").encode()
    if pred.exists():assert pred.read_bytes()==encoded
    else:pred.write_bytes(encoded)
    calls=json.loads(pred.read_bytes())
    summary=dict(source={d:counts for d,(counts,_) in sources.items()},call_digest=sha256(encoded).hexdigest(),
        fit=dict(all=len(fit),usable=len(train),heads=len({r["head"] for r in train}),
                 missing=sum(r["head"] is None for r in fit),held_heads=sum(r["head"] in heads for r in fit),
                 held_formula=sum(r["context"] in formulae for r in fit)),
        learned={key:dict(c) for key,c in models["coda"].items()},panels={})
    for d in PINS:
        rs=[r for r in held if r["doc"]==d]
        cs=[r for r in calls if r["doc"]==d]
        for a,b in zip(rs,cs,strict=True):assert (a["line"],a["index"])==(b["line"],b["index"])
        metrics={}
        for f in FIELDS:
            by={v:Counter(dict.fromkeys(("correct","wrong","abstain"),0)) for v in FORMS}
            head_correct=defaultdict(list)
            for r,c in zip(rs,cs):
                answer=c[f]
                by[r["truth"]]["abstain" if answer is None else "correct" if answer==r["truth"] else "wrong"]+=1
                if r["head"]:head_correct[r["head"]].append(answer==r["truth"])
            metrics[f]=dict(classes=by,head_accuracy=sum(sum(v)/len(v) for v in head_correct.values())/len(head_correct) if head_correct else None)
        groups=defaultdict(list)
        for j,r in enumerate(rs):groups[r["block"],r["position"]].append(j)
        rng=random.Random(12871288)
        hits=sum(c["coda"]==r["truth"] for r,c in zip(rs,cs))
        ge=0
        for _ in range(1999):
            n=0
            for js in groups.values():
                labels=[rs[j]["truth"] for j in js]
                rng.shuffle(labels)
                n+=sum(y==cs[j]["coda"] for j,y in zip(js,labels))
            ge+=n>=hits
        copy=Counter()
        for c in cs:
            if c["coda"] is None:copy["undefined"]+=1
            else:
                copy["coda_hits"]+=1
                for f in FIELDS[1:]:copy[f+"_hits"]+=int(c[f]==c["coda"])
        summary["panels"][d]=dict(held=len(rs),known_heads=len({r["head"] for r in rs if r["head"]}),
            missing_heads=sum(not r["head"] for r in rs),reversed_vowel=sum(r["reverse"] for r in rs),
            by_block=dict(Counter(r["block"] for r in rs)),scores=metrics,permuted_ge=ge,conditional_tail=(1+ge)/2000,
            coda_copy=copy)
    (OUT/"results.json").write_text(json.dumps(summary,indent=2,sort_keys=True)+"\n")
    for d,x in summary["panels"].items():
        print(d,x["held"],x["missing_heads"],x["conditional_tail"])
        for f,row in x["scores"].items():print(f,sum((Counter(c) for c in row["classes"].values()),Counter()),row["head_accuracy"])

if __name__=="__main__":run()
