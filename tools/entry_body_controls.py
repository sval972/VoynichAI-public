"""Two entries from the same physical page. Historical development controls only."""
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from xml.etree import ElementTree as ET
import json
import math
import random
import re
import sys

from tools.herbal_control_opportunity import NS, file_checked
from tools.forward_column_controls import NEW, checked

OUT=Path("results/feasibility/entry_body")


def lex(text):
    return re.findall(r"[^\W\d_]+|¤",text.casefold())


def french():
    receipt=next(r for r in json.loads((NEW/"receipt.json").read_bytes()) if r["file"]=="bnf_tc.xml")
    root=ET.fromstring(checked(NEW/receipt["file"],receipt["sha256"]))
    def body(n):
        if n.tag in {"del","sup","head","figure","comment","exp","hr"}: return ""
        if n.tag in {"ill","gap"}: return " ¤ "
        if n.tag=="lb": return " "
        return (n.text or "")+"".join(body(c)+(c.tail or "") for c in n)
    rows=[]
    for n in root.findall("div"):
        m=re.fullmatch(r"p(\d+)([rv])_(\d+)",n.get("id",""))
        if not m or n.find("head") is None or {"continued","continues","part"} & n.attrib.keys(): continue
        words=lex(" ".join(body(ab) for ab in n.findall("ab") if not ab.get("margin")))
        if words: rows.append((2*int(m[1])+int(m[2]=="v"),n.get("id"),words))
    return rows


def gerard():
    root=ET.fromstring(file_checked("gerard_A01622.xml","cb6659693f7faa1e36f22c564dddda1cf09b73beee2bf10993c4d3206bf6afc2"))
    # Preserve physical page changes even inside a heading. Register the page
    # on which each heading BEGINS. Only body on that same side is eligible.
    page=0
    rows=[]
    def walk(node, chapter=None, title=False):
        nonlocal page
        tag=node.tag.rsplit("}",1)[-1]
        if tag=="pb":
            page+=1
            return
        if tag=="div" and node.get("type")=="chapter":
            chapter=[page,len(rows),[]]
            rows.append(chapter)
        title=title or tag in {"head","figure","note","fw","label"}
        def keep(s):
            if s and chapter is not None and not title and chapter[0]==page:
                chapter[2].append(s)
        keep(node.text)
        for c in node:
            walk(c,chapter,title)
            keep(c.tail)
    walk(root.find(".//"+NS+"text"))
    return [(p,str(i),lex("".join(parts))) for p,i,parts in rows if parts]


@lru_cache(None)
def role(w):
    return sha256(("entry-role-v1/"+w).encode()).digest()[0]%2


@lru_cache(maxsize=200000)
def near(a,b):
    if a==b: return True
    if len(a)>len(b): return near(b,a)
    if min(len(a),len(b))>=4 and a[:3]==b[:3] and a[:min(len(a),len(b))-1]==b[:min(len(a),len(b))-1]: return True
    if len(a)==len(b): return sum(x!=y for x,y in zip(a,b))<=1
    return len(b)==len(a)+1 and any(a==b[:i]+b[i+1:] for i in range(len(b)))


def windows(w):
    if len(w)<24: return [],[]
    cue=[x for x in w[:8] if x!="¤" and role(x)==0][:3]
    return cue,[x for x in w[12:24] if x!="¤" and role(x)==1]


def inputs(groups):
    cues,ans=zip(*(windows(w) for w in groups))
    union=set().union(*map(set,cues))
    clean=[[w for w in ws if all(not near(x,w) for x in union)][:3] for ws in ans]
    return (cues,clean) if all(len(x)==3 for x in (*cues,*clean)) else None


def train(rows):
    ab,a,b=Counter(),Counter(),Counter()
    for _,_,words in rows:
        io=inputs([words])
        if not io: continue
        cues,bodies=io
        for x in cues[0]:
            for y in bodies[0]: ab[x,y]+=1; a[x]+=1; b[y]+=1
    def weight(x,y):
        n=ab[x,y]
        return n/(n+2)*math.log1p(n*ab.total()/(a[x]*b[y])) if n else 0
    return weight


def hashorder(s): return sha256(str(s).encode()).digest()


def prepared(rows):
    pages=defaultdict(list)
    for page,ident,w in rows:
        if len(w)>=24: pages[page].append((ident,w))
    pairs=[]
    for page,items in sorted(pages.items()):
        for (i,a),(j,b) in sorted(combinations(items,2),key=lambda v:hashorder((v[0][0],v[1][0]))):
            data=inputs([a,b])
            if data:
                pairs.append((page,i,j,data))
                break
    return pairs


def grade(rows,seed=6749):
    pairs=prepared(rows)
    out=[]
    for fold in range(5):
        # Contiguous 16-side blocks, plus one entire buffer block on either
        # side. Same folio and its adjacent sides cannot occur in fitting.
        trainrows=[r for r in rows if (r[0]//16-fold)%5 in (2,3)]
        weight=train(trainrows)
        for p,i,j,(cues,bodies) in pairs:
            if p//16%5!=fold: continue
            def delta(fn):
                return sum(fn(x,y)*(1 if u==v else -1) for u,c in enumerate(cues)
                           for v,b in enumerate(bodies) for x in c for y in b)
            def echo(x,y):
                return len(set(zip(x,x[1:])) & set(zip(y,y[1:])))
            scores=[delta(weight),delta(lambda x,y:-abs(len(x)-len(y))),delta(echo)]
            out.append(dict(page=p,block=p//16,ids=[i,j],call=[int(s>1e-10)-int(s< -1e-10) for s in scores]))
    return out


def summary(rows):
    return [{s:sum(r["call"][i]==k for r in rows) for s,k in
           (("correct",1),("wrong",-1),("abstain",0))} for i in range(3)]


def passes(rows):
    if not rows: return False
    credit=[(r["correct"]+.5*r["abstain"])/len(rows) for r in summary(rows)]
    return credit[0]>=.60 and credit[0]-max(.5,*credit[1:])>=.10-1e-12


def matched_panels(rows):
    layout=json.loads((OUT/"layout.json").read_bytes())
    shape=sorted(Counter(tuple(r["sheet"]) for r in layout.values() if r["has_pair"]).values(),reverse=True)
    blocks=defaultdict(list)
    for r in sorted(rows,key=lambda r:hashorder(("matched",r["page"]))):
        blocks[r["block"]].append(r)
    panels=[]
    while True:
        chosen=[]
        for count in shape:
            candidates=[k for k,v in blocks.items() if k not in chosen and len(v)>=count]
            if not candidates: return panels
            chosen.append(min(candidates,key=lambda k:(len(blocks[k]),hashorder(k))))
        subset=[r for k,count in zip(chosen,shape) for r in blocks.pop(k)[:count]]
        panels.append(dict(pages=[r["page"] for r in subset],scores=summary(subset),passes=passes(subset)))


def nonsensical(rows):
    # Preserve each entry's length, page, role counts by position and a
    # recurring entry template. Draw replacements from the same work by role.
    rng=random.Random(20261201)
    pool=defaultdict(list)
    for _,_,words in rows:
        for w in words:
            if w!="¤": pool[role(w)].append(w)
    bags=[[{r:[rng.choice(pool[r]) for _ in range(12)] for r in (0,1)}
           for _ in range(2)] for _ in range(7)]
    result=[]
    for p,i,words in rows:
        style=rng.choice(bags)
        result.append((p,i,[w if w=="¤" else rng.choice(style[int(j>=8)][role(w)]
            if rng.random()<.45 else pool[role(w)]) for j,w in enumerate(words)]))
    return result


def run():
    result={}
    for name,rows in [("BnF_fr640",french()),("Gerard",gerard())]:
        real=grade(rows); fake=grade(nonsensical(rows)); rng=random.Random(1679)
        # Relabel each page's two candidate partners independently. Eligibility
        # and all three association scores are symmetric under this exchange.
        null=0
        for _ in range(999):
            perm=[]
            for row in real:
                sign=rng.choice((-1,1))
                perm.append(dict(call=[c*sign for c in row["call"]]))
            null+=passes(perm)
        result[name]=dict(entries=len(rows),long=sum(len(w)>=24 for _,_,w in rows),
            pages_two=sum(n>=2 for n in Counter(p for p,_,w in rows if len(w)>=24).values()),
            pairs=len(real),blocks=len({r["block"] for r in real}),real=summary(real),admit=passes(real),
            matched=matched_panels(real),local_template=dict(pairs=len(fake),counts=summary(fake),admit=passes(fake),
                matched=matched_panels(fake)),
            shuffled_admissions=null,shuffles=999,details=real)
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/"historical.json").write_text(json.dumps(result,indent=1)+"\n")
    print({k:{x:y for x,y in v.items() if x!="details"} for k,v in result.items()})


if __name__=="__main__":
    if sys.argv[1]=="inventory":
        for name,rows in [("French",french()),("Gerard",gerard())]:
            p=prepared(rows);print(name,len(rows),len(p),len({x[0]//16 for x in p}))
    elif sys.argv[1]=="controls": run()
