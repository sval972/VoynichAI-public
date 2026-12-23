"""External development controls only. No manuscript target adapter."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import groupby
from math import log2
from pathlib import Path
from random import Random
from statistics import mean
import json
import re
import unicodedata
import xml.etree.ElementTree as ET

from tools.menota_paired_sources import body, tag
from tools.paired_historical_reflow import EXCLUDE, LAYERS, law, surface, wrap

OUT = Path("results/feasibility/line_carryover")
SEED = 240003


class Association:
    def __init__(self, lines):
        self.pairs = Counter((a[-1], b[0]) for line in lines
                             for a, b in zip(line, line[1:]) if a and b)
        self.x, self.y = Counter(), Counter()
        for (x,y), n in self.pairs.items():
            self.x[x] += n
            self.y[y] += n
        self.total = self.y.total() + len(self.y) + 1

    def score(self, a, b):
        x,y = a[-1],b[0]
        p = (self.y[y]+1)/self.total
        return log2((self.pairs[x,y]+4*p)/((self.x[x]+4)*p))


def units(s):
    groups = []
    for c in unicodedata.normalize("NFC", s.casefold()):
        if unicodedata.combining(c) and groups:
            groups[-1] += c
        else:
            groups.append(c)
    return tuple(groups)


def stats(rows, model):
    # Rows contain four word roles in forward/reverse order and an optional
    # second quartet translated by two words, with unchanged token distances.
    if not rows:
        return {"n":0}
    def diff(q):
        return model.score(q[0],q[1])-model.score(q[2],q[3])
    full, paired, depth = defaultdict(list), defaultdict(list), defaultdict(list)
    raw = []
    for doc,i,third,q,w in rows:
        d = diff(q)
        full[doc].append(d)
        depth[third].append(d)
        raw.append(d)
        if w:
            paired[doc].append((d,diff(w)))
    result = dict(n=len(rows),blocks=len(full),cross=mean(mean(v) for v in full.values()),
                  forward_greater=sum(d>0 for d in raw),ties=raw.count(0),
                  thirds={k:[len(v),mean(v)] for k,v in depth.items()})
    # Leave ends fixed and permute start-role pairs among other blocks at the same depth.
    pools = defaultdict(lambda:defaultdict(list))
    for doc,i,_,q,_ in rows:
        pools[i][doc].append(q)
    null,matched_depth = defaultdict(list),defaultdict(list)
    for bucket in pools.values():
        docs = sorted(bucket)
        if len(docs)<2:continue
        for j,doc in enumerate(docs):
            other = bucket[docs[(j+1)%len(docs)]]
            for k,q in enumerate(bucket[doc]):
                r=other[k%len(other)]
                null[doc].append(diff((q[0],r[1],q[2],r[3])))
                matched_depth[doc].append(diff(q))
    result.update(depth_null_n=sum(map(len,null.values())),
                  depth_null=mean(mean(v) for v in null.values()) if null else None,
                  depth_matched_observed=mean(mean(v) for v in matched_depth.values()) if null else None)
    result["paired_n"] = sum(map(len,paired.values()))
    result["paired_blocks"] = len(paired)
    if not paired:return result
    means = [(mean(x),mean(y)) for vals in paired.values() for x,y in [zip(*vals)]]
    x,y = map(mean,zip(*means))
    result.update(paired_cross=x,within=y,ratio=None)
    if len(means)<2:return result
    rng = Random(SEED)
    draws = []
    for _ in range(2000):
        xs,ys = zip(*rng.choices(means,k=len(means)))
        draws.append((mean(xs),mean(ys)))
    def interval(z):
        z=sorted(z)
        return [z[49],z[1949]]
    result["within_interval"]=interval(b for a,b in draws)
    if result["within_interval"][0]>0:result["ratio"]=x/y
    result["contrasts"]={str(c):[x-c*y,interval(a-c*b for a,b in draws)]
                         for c in (.25,.5,1)}
    return result


def observations(blocks, *, shuffled=False):
    rng=Random(SEED)
    for doc,runs in blocks.items():
        for run in runs:
            lines=list(run)
            if shuffled and len(lines)>3:
                middle=lines[1:-1]
                rng.shuffle(middle)
                lines[1:-1]=middle
            for i in range(1,len(lines)-2):
                a,b,c=lines[i:i+3]
                if not a or not b:continue
                q=(a[-1],b[0],b[-1],a[0])
                w=(b[1],b[2],c[1],a[2]) if len(a)>=4 and len(b)>=4 and c and len(c)>=3 else None
                yield doc,i,3*i//len(lines),q,w


def results(blocks,model):
    return {name:stats(list(observations(blocks,shuffled=sh)),model)
            for name,sh in [("ordered",False),("shuffled",True)]}


def train(blocks):
    return Association(line for runs in blocks.values() for run in runs for line in run if line)


def french_lines(ab):
    # Preserve every lb. Uncertain strings invalidate the whole physical row.
    def render(e):
        if e.tag=="lb":return "\x1e"
        if e.tag in {"comment","exp","mark","head"}:return ""
        if e.tag in {"del","sup","ill","gap","add","figure","unclear"}:
            return "¤"+"\x1e"*sum(1 for _ in e.iter("lb"))+"¤"
        return (e.text or "")+"".join(render(c)+(c.tail or "") for c in e)
    raw=render(ab).split("\x1e")
    lines=[]
    for i,s in enumerate(raw):
        if "¤" in s or s.rstrip().endswith(("-","=")) or i and raw[i-1].rstrip().endswith(("-","=")):
            lines.append(None)
        else:
            lines.append([units(w) for w in re.findall(r"[^\W\d_]+",s)])
    return lines


def clean_runs(lines):
    return [list(g) for ok,g in groupby(lines,bool) if ok]


def french():
    p=Path("literature/raw/ENTRY_AND_COLUMN_20261201/bnf_tc.xml")
    assert sha256(p.read_bytes()).hexdigest()=="daa3a09334a6e4077812aa21f457c08b49cf82d1685e89a8fa9d4aa1eb9e64b8"
    library=ET.parse(p)
    fit,test=defaultdict(list),defaultdict(list)
    item=defaultdict(list)
    # Edition notes 10/11, 15/34/16, 20/69. Two lines mix records;
    # exclude both adjoining seams for a four-edge comparison.
    keys={("p001r_3",0):({0,*range(3,10),*range(13,23)},{10,23}),
          ("p001r_3",1):({*range(22),*range(25,36)},set()),
          ("p169r_1",0):({*range(2,5),*range(6,9),*range(11,36)},{9,10})}
    keys_count=Counter()
    for n in library.findall("div"):
        m=re.fullmatch(r"p(\d+)([rv])_(\d+)",n.get("id",""))
        if not m or set(n.attrib)&{"part","continues","continued"}:continue
        num=int(m[1])
        if n.get("id") in {"p001r_3","p169r_1"}:
            for j,ab in enumerate(n.findall("ab")):
                key=(n.get("id"),j)
                lines=french_lines(ab)
                keys_count["physical_seams"]+=len(lines)-1
                limits=keys.get(key,(set(),set()))
                for i in range(len(lines)-1):
                    name="item" if i in limits[0] else "wrap" if i in limits[1] else "unknown"
                    keys_count[name]+=1
                for row in observations({key[0]:[lines]}):
                    name="item" if row[1] in limits[0] else "wrap" if row[1] in limits[1] else "unknown"
                    if name!="unknown" and lines[row[1]-1] and lines[row[1]+2]:
                        item[name].append(row)
            continue
        if not 3<=num<=167 or n.find("head") is None or "lists" in n.get("categories",""):continue
        doc=m[1]  # Keep both faces together for the registered French folio weighting.
        for ab in n.findall("ab"):
            if not ab.get("margin"):
                (fit if num%2 else test)[doc].extend(clean_runs(french_lines(ab)))
    model=train(fit)
    return dict(fit_count=model.pairs.total(),prose=results(test,model),keyed=keys_count,
                lists={k:stats(v,model) for k,v in item.items()},
                list_by_face={k:{doc:stats([r for r in v if r[0]==doc],model)
                                   for doc in sorted({r[0] for r in v})} for k,v in item.items()})


def split_lines(root,level):
    # Recover only complete prose lines with a single documented break inside
    # one graphic word. Other physical events or editorial uncertainty are barriers.
    pages=defaultdict(list)
    page=number=None
    line=[]
    bad=True
    joins=set()
    def walk(e,in_p=False,hidden=False):
        nonlocal line,bad,page,number
        t=tag(e)
        if t in LAYERS and t!=level:return
        if t=="p":
            bad=True
        hidden |= t in EXCLUDE
        if hidden:bad=True
        if t in {"lb","pb","cb"} and e.get("ed")=="ms":
            if t=="lb":
                v=e.get("n","")
                v=int(v) if v.isdecimal() else None
                if number is not None and v==number+1:
                    pages[page].append((number,line if not bad and line else None))
                number=v
                bad=hidden or not in_p
            else:
                if t=="pb":page=e.get("n")
                number=None
                bad=True
            line=[]
            return
        if t=="w":
            layers=[c for c in e if tag(c)==level]
            if len(layers)!=1:
                bad=True
                return
            layer=layers[0]
            breaks=[c for c in layer.iter() if tag(c) in {"pb","lb","cb"} and c.get("ed")=="ms"]
            if not breaks:
                word=surface(e,level)
                if word and not hidden:line.append(word)
                else:bad=True
                return
            if len(breaks)==1 and breaks[0] in list(layer) and tag(breaks[0])=="lb":
                pos=list(layer).index(breaks[0])
                pieces=[]
                for txt,children in [(layer.text,list(layer)[:pos]),(breaks[0].tail,list(layer)[pos+1:])]:
                    fake=ET.Element("w")
                    child=ET.SubElement(fake,level)
                    child.text=txt
                    child.extend(children)
                    pieces.append(surface(fake,level))
                if all(pieces) and in_p and not hidden:
                    line.append(pieces[0])
                    joins.add((page,number))
                    walk(breaks[0],in_p,hidden)
                    line.append(pieces[1])
                    return
            bad=True
            for br in breaks:walk(br,in_p,True)
            return
        for c in e:walk(c,in_p or t=="p",hidden)
        if t=="p":bad=True
    walk(root)
    rows=[]
    for p,seq in pages.items():
        for j in range(1,len(seq)-2):
            quad=seq[j-1:j+3]
            if not all(l and k==quad[0][0]+i for i,(k,l) in enumerate(quad)):continue
            if (p,seq[j][0]) not in joins:continue
            a,b=seq[j][1],seq[j+1][1]
            rows.append((p,seq[j][0],3*j//len(seq),(a[-1],b[0],b[-1],a[0]),None))
    return rows,len(joins)


def menota():
    root=body("AM-302-fol")
    order=[e.get("n") for e in root.iter() if tag(e)=="pb" and e.get("ed")=="ms"]
    sides=set(order[:len(order)//2])
    out={}
    for level,width,alt in [("facs",51,(39,63)),("dipl",53,(40,66))]:
        blocks,_=law(root,level)
        model=train({p:r for p,r in blocks.items() if p in sides})
        arms=[defaultdict(list) for _ in range(3)]
        for p,runs in blocks.items():
            if p in sides:continue
            for run in runs:
                triple=(run,wrap(run,(width,)),wrap(run,alt))
                if min(map(len,triple))>=4:
                    for arm,lines in zip(arms,triple):arm[p].append(lines)
        rows,total=split_lines(root,level)
        out[level]=dict(fit_count=model.pairs.total(),arms={k:results(v,model) for k,v in
                        zip(("physical","fixed","alternating"),arms)},all_located_splits=total,
                        splits=stats([r for r in rows if r[0] not in sides],model))
    return out


def templates():
    def source(start,stop,trend=False):
        blocks={}
        for doc in range(start,stop):
            rng=Random(SEED+doc)
            lines=[]
            for i in range(18):
                role=(i//6 if trend else i)%3
                # An independent form per field. Adjacent fields use the learned tag;
                # cross-line tags agree solely because the item schedule is ordered.
                tags=[role]+[rng.randrange(3) for _ in range(6)]+[(role+1)%3]
                lines.append([f"{a}{rng.randrange(100)}{b}" for a,b in zip(tags,tags[1:])])
            blocks[doc]=[lines]
        return blocks
    model=train(source(0,12))
    return {k:results(source(12,24,t),model) for k,t in [("ordered_items",False),("depth_trend",True)]}


if __name__=="__main__":
    OUT.mkdir(exist_ok=True,parents=True)
    for name,fn in [("french",french),("menota",menota),("templates",templates)]:
        (OUT/(name+".json")).write_text(json.dumps(fn(),indent=2)+"\n",encoding="utf8")
