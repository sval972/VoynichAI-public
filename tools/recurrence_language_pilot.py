"""Run inventory, calibration and held historical controls in separate stages."""
import argparse
import hashlib
import json
import math
import random
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

from lxml import html
from recurrence_history_sources import ROOT, WORKS

OUT = Path("results/preparation/20261128_return_distance")
LANGS = ("la","it","fr")


def windows(author, lang):
    raw = (ROOT/(author+".html")).read_bytes()
    receipt = next(r for r in json.loads((ROOT/"receipt.json").read_text(encoding="utf-8")) if r["author"]==author)
    assert hashlib.sha256(raw).hexdigest()==receipt["sha256"]
    tree = html.fromstring(raw.decode("utf-8"))
    main = tree.xpath('//*[@id="mw-content-text"]')[0]
    for node in main.xpath('.//table|.//sup|.//style|.//script|.//aside|.//blockquote|.//ol|.//ul|.//nav|.//*[@class="pagenum"]|.//*[contains(@class,"ws-noexport")]'):
        node.drop_tree()
    ps = []
    for p in main.xpath(".//p"):
        if p.xpath('./ancestor::*[contains(@class,"reference") or contains(@class,"noprint")]'):
            continue
        if any(i.get("lang","").split("-")[0] not in ("",lang) for i in p.iter()):
            continue
        s = p.text_content()
        if re.search('[«»“”„"]',s) or s.count(" ")<20:
            continue
        s = unicodedata.normalize("NFKD",s.lower().replace("œ","oe").replace("æ","ae"))
        s = re.sub("[^a-z]","",s)
        if len(s)>=96:
            ps.append(s)
    return [s[i:i+96] for s in ps[2:-2] for i in range(0,len(s)-95,96)]


def collect():
    blocks = {a:windows(a,l) for l,_,a,_ in WORKS}
    owners = defaultdict(set)
    for a,items in blocks.items():
        for s in items:
            for i in range(77):
                owners[s[i:i+20]].add(a)
    selected,inventory = {},{}
    for _,role,a,_ in WORKS:
        available = [s for s in dict.fromkeys(blocks[a]) if all(len(owners[s[i:i+20]])==1 for i in range(77))]
        n = 32 if role=="fit" else 8
        inventory[a] = [len(blocks[a]),len(available),n]
        if len(available)>=n:
            selected[a] = [available[(2*i+1)*len(available)//(2*n)] for i in range(n)]
    return inventory,selected


def features(excerpts, alias_seed, shuffle_seed=None):
    alphabet = list(range(26))
    random.Random(alias_seed).shuffle(alphabet)
    transitions, freq = Counter(),Counter()
    for i,s in enumerate(excerpts):
        seq = [alphabet[ord(c)-97] for c in s]
        if shuffle_seed is not None:
            random.Random(f"{shuffle_seed}/{i}").shuffle(seq)
        for rank,count in enumerate(sorted(Counter(seq).values(),reverse=True)):
            freq[rank]+=count
        last,previous = {},None
        for j,c in enumerate(seq):
            distance = j-last.get(c,-100)
            symbol = distance if distance<=32 else 0
            last[c] = j
            if previous is not None:
                transitions[previous,symbol]+=1
            previous = symbol
    return transitions,freq


def scores(train, pair):
    tr,fr = pair
    log_t,log_f = [],[]
    for l in LANGS:
        ft,ff=train[l]
        totals=Counter()
        for (p,_),cnt in ft.items():
            totals[p]+=cnt
        log_t.append(sum(n*math.log((ft[p,q]+0.5)/(totals[p]+16.5)) for (p,q),n in tr.items())/tr.total())
        log_f.append(sum(n*math.log((ff[k]+0.5)/(ff.total()+13)) for k,n in fr.items())/fr.total())
    return [log_t,log_f]


def order(rows,excluded):
    indices=sorted((i for i in range(3) if LANGS[i]!=excluded),key=lambda i:-rows[i])
    i,j=indices[:2]
    return LANGS[i],rows[i],rows[i]-rows[j]


def trials(data,method):
    for a,r in data.items():
        for sh in ("original","shuffle"):
            for mask in (None,*LANGS):
                yield a,r["language"],sh,mask,order(r[sh][method],mask)


def tune(data,i):
    ts=list(trials(data,i))
    tops={x[-1][1] for x in ts}
    gaps={x[-1][2] for x in ts}
    tops.add(max(tops)+1)
    gaps.add(max(gaps)+1)
    best=None
    for t in tops:
        for m in gaps:
            accepted=[(l,sh,k,a) for _,l,sh,k,(a,s,d) in ts if s>=t and d>=m and d>0]
            if any(sh=="shuffle" or l!=a for l,sh,k,a in accepted):
                continue
            key=(sum(k is None for _,_,k,_ in accepted),sum(k is not None for _,_,k,_ in accepted),m,t)
            if best is None or key>best:
                best=key
    return {"absolute":best[3],"margin":best[2],"cal_full":best[0],"cal_reduced":best[1]}


def dump(name,data):
    path=OUT/name
    s=json.dumps(data,sort_keys=True,indent=2)+"\n"
    if path.exists() and path.read_text(encoding="utf-8")!=s:
        raise ValueError(f"Refusing to overwrite different {name}")
    path.write_text(s,encoding="utf-8")


def main(stage):
    inventory,selected=collect()
    OUT.mkdir(parents=True,exist_ok=True)
    dump("source_counts.json",inventory)
    if stage=="inventory":
        print(inventory)
        return
    assert len(selected)==len(WORKS)
    training={l:features(selected[a],a) for l,r,a,_ in WORKS if r=="fit"}
    if stage=="hold":
        thresholds=json.loads((OUT/"thresholds.json").read_text())
    data={}
    for l,role,a,_ in WORKS:
        if role!=stage:
            continue
        r={"language":l}
        for sh in ("original","shuffle"):
            seed = "permutation/"+a if sh=="shuffle" else None
            f = features(selected[a],"primary/"+a,seed)
            other = features(selected[a],"secondary/"+a,seed)
            assert f==other and f[0].total()==8*95 and f[1].total()==8*96
            r[sh]=scores(training,f)
            assert r[sh]==scores(training,other)
        assert r["original"][1]==r["shuffle"][1]
        data[a]=r
    dump(stage+"_scores.json",data)
    if stage=="cal":
        dump("thresholds.json",[tune(data,i) for i in range(2)])
        return
    data=json.loads((OUT/"hold_scores.json").read_text())
    for i,name in enumerate(("transitions","frequency")):
        answers=[]
        for a,l,sh,k,(pred,s,d) in trials(data,i):
            accept=s>=thresholds[i]["absolute"] and d>=thresholds[i]["margin"] and d>0
            answers.append(dict(work=a,true=l,stream=sh,withdrawn=k,answer=pred if accept else None))
        dump(name+"_answers.json",answers)
        print(name,[(r["work"],r["answer"]) for r in answers if r["stream"]=="original" and r["withdrawn"] is None])


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("stage",choices=["inventory","cal","hold"])
    main(parser.parse_args().stage)
