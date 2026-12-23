"""Recovery of a separate editorial grade on eight published calibration offers."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import pairwise
from pathlib import Path
import re
import unicodedata

from lxml import html
from tools import phase1_lock_calibration as c
from tools.monitored_study_pass import run

OUT=Path("results/preparation/phase1/decoded_practice_spaces")
BARRIER="\ue000"
REMOVE='.//table|.//sup|.//style|.//script|.//aside|.//blockquote|.//ol|.//ul|.//nav|.//*[@class="pagenum"]|.//*[contains(@class,"ws-noexport")]'


def projection(text):
    letters=[]
    origins=[]
    for offset,char in enumerate(text):
        for x in unicodedata.normalize("NFKD",char.lower().replace("œ","oe").replace("æ","ae")):
            if "a"<=x<="z":
                letters.append(x)
                origins.append(offset)
    def label(left,right):
        if left==right:return "ambiguous_shared_character"
        gap=text[left+1:right]
        categories=[unicodedata.category(x) for x in gap]
        if BARRIER in gap:return "ambiguous_markup"
        if any(k!="Zs" and k[:1] not in ("P","M") for k in categories):
            return "ambiguous_other_or_layout"
        if "Zs" in categories:return "whitespace"
        if any(k.startswith("P") for k in categories):return "punctuation_without_space"
        return "adjacent"
    return "".join(letters),[label(i,j) for i,j in pairwise(origins)]


def paragraphs(record,numbers):
    raw=(c.ROOT/(record["author"]+".html")).read_bytes()
    assert sha256(raw).hexdigest()==record["sha256"]
    ordinal=iter(range(100000))
    doc=html.fromstring(re.sub(r"<p(?=[\s>])",lambda _:f'<p data-cap="{next(ordinal)}"',raw.decode()))
    main=doc.xpath('//*[@id="mw-content-text"]')[0]
    out={}
    for idx in sorted(numbers):
        node,=main.xpath(f'.//p[@data-cap="{idx}"]')
        for mark in node.xpath(REMOVE):
            mark.tail=BARRIER+(mark.tail or "")
            mark.drop_tree()
        for br in node.xpath(".//br|.//wbr"):
            br.tail=BARRIER+(br.tail or "")
        out[idx]=projection(node.text_content())
    return out


def segments(record,addresses,committed):
    ps=paragraphs(record,{a[0] for a in addresses})
    result=[]
    for (idx,left,right),target in zip(addresses,committed,strict=True):
        letters,labels=ps[idx]
        assert right-left==len(target) and letters[left:right]==target, "unverified segment"
        result.append((target,labels[left:right-1]))
    return result


def train(rows):
    positives=Counter()
    totals=Counter()
    counts=Counter()
    for text,labels in rows:
        for (a,b),g in zip(pairwise(text),labels,strict=True):
            counts[g]+=1
            if g.startswith("ambiguous"):continue
            totals[a,b]+=1
            positives[a,b]+=g=="whitespace"
    global_rate=Fraction(positives.total()+1,totals.total()+2)
    return global_rate,{k:(positives[k]+8*global_rate)/(n+8) for k,n in totals.items()},dict(counts)


def forecasts(letters,own,other):
    pairs=list(pairwise(letters))
    probabilities=[own[1].get(k,own[0]) for k in pairs]
    return dict(own=probabilities,global_rate=[own[0]]*len(pairs),
                other=[other[1].get(k,other[0]) for k in pairs],
                shifted=probabilities[-1:]+probabilities[:-1])


def score(probabilities,labels):
    ix=[(i,int(g=="whitespace")) for i,g in enumerate(labels) if not g.startswith("ambiguous")]
    assert ix
    return {k:sum((p[i]-y)**2 for i,y in ix)/len(ix) for k,p in probabilities.items()}


def main():
    assert projection("œ t’û.A"+BARRIER+"b\nc")[1]==["ambiguous_shared_character","whitespace",
        "punctuation_without_space","punctuation_without_space","ambiguous_markup","ambiguous_other_or_layout"]
    allowed={"Livy","Voltaire","Guizot","Sallust"}
    records={r["author"]:r for r in c.load(c.ROOT/"receipt.json") if r["author"] in allowed}
    alloc=c.load(c.OUT/"allocation.json")["addresses"]
    refs=c.load(c.BOX/"reference.json")
    models={}
    for lang,ref in c.MODEL.items():
        addr=[x for t in alloc[ref][:12] for x in t]
        words=[x for t in refs[lang][:12] for x in t]
        assert len(addr)==len(words)==36
        models[lang]=train(segments(records[ref],addr,words))
    released=c.load(c.OUT/"practice.json")["sealed"]
    for kind in ("predictions","calls"):
        assert sha256((c.BOX/(kind+".json")).read_bytes()).hexdigest()==released[kind]
    predictions=c.load(c.BOX/"predictions.json")
    calls=c.load(c.BOX/"calls.json")
    pending={}
    for a in ("Guizot","Sallust"):
        for i in range(4):
            handle=c.key(["query",a,i,"full"])[:24]
            lang=calls[handle][0]
            own,other=models[lang],models[{"F":"L","L":"F"}[lang]]
            letters=[None if x is None else chr(97+x) for x in predictions[handle][0]]
            assert len(letters)==144
            pending[a,i]=(handle,lang,letters,forecasts(letters,own,other))
    seal=c.save(OUT/"forecast_commitment.json",{
        f"{a}/{i}":c.key({k:list(map(str,ps)) for k,ps in probs.items()})
        for (a,i),(_,_,_,probs) in pending.items()})
    keys=c.load(c.BOX/"practice_key.json")
    details=[]
    summaries={}
    for a in ("Guizot","Sallust"):
        addr=[t[2] for t in alloc[a]]
        targets=[]
        for i in range(4):
            h=pending[a,i][0]
            author,ordinal,arm,_,gold=keys[h]
            assert (author,ordinal,arm)==(a,i,"full")
            targets.append("".join(chr(97+x) for x in gold))
        all_scores=[]
        for i,(target,labels) in enumerate(segments(records[a],addr,targets)):
            _,lang,letters,probs=pending[a,i]
            own,other=models[lang],models[{"F":"L","L":"F"}[lang]]
            metrics=score(probs,labels)
            all_scores.append(metrics)
            usable_pairs=[pair for pair,g in zip(pairwise(letters),labels,strict=True) if not g.startswith("ambiguous")]
            details.append(dict(author=a,suffix=i,grades=dict(Counter(labels)),
                own_fallback=sum(k not in own[1] for k in usable_pairs),
                other_fallback=sum(k not in other[1] for k in usable_pairs),
                abstained_letter_pairs=sum(None in k for k in usable_pairs),
                decoded={k:float(v) for k,v in metrics.items()},
                gold={k:float(v) for k,v in score(forecasts(target,own,other),labels).items()}))
        blocks=[]
        for leave in (None,0,1,2,3):
            subset=[m for i,m in enumerate(all_scores) if i!=leave]
            mean={k:sum(m[k] for m in subset)/len(subset) for k in subset[0]}
            blocks.append(dict(omit=leave,mean={k:float(v) for k,v in mean.items()},
                               strictly_better={k:mean["own"]<v for k,v in mean.items() if k!="own"}))
        summaries[a]=blocks
    return dict(nominated=all(all(row["strictly_better"].values()) for rows in summaries.values() for row in rows),
                grades_and_scores=details,author_means=summaries,prior_strength=8,prediction_commitment=seal,
                references={lang:dict(global_rate=float(m[0]),distinct_pairs=len(m[1]),grades=m[2]) for lang,m in models.items()},
                source_pins={a:r["sha256"] for a,r in records.items()})


if __name__=="__main__":
    OUT.mkdir(parents=True,exist_ok=True)
    run(OUT,"comparison",main,cpu_cap=120)
