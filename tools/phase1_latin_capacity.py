"""Body-only intake and nonwrapping capacity of five licensed historical prose works."""
from collections import Counter,defaultdict,deque
from hashlib import sha256
from html import unescape
from pathlib import Path
from random import Random
from xml.etree import ElementTree as ET
import json
import re
import sys
from src.statistics.campaign_generators import normalized_words,Naibbe,script_line
from src.statistics.campaign_rivals import CoordinateCode
from src.statistics.campaign_books import ordered_pages,records,seed_for

ROOT=Path("literature/raw")
OUT=Path("results/preparation/phase1/latin_capacity")
BARRIER="\u241e"
MODES=("plain","abbreviate","delete","naibbe","coordinate")
END={"Livy":60,"Sallust":61,"Caesar":54,"Tacitus":90}


def save(name,obj):
    raw=(json.dumps(obj,sort_keys=True,indent=2)+"\n").encode()
    p=OUT/name
    if p.exists():assert p.read_bytes()==raw
    else:p.write_bytes(raw)


def roman(value):
    values=dict(I=1,V=5,X=10,L=50,C=100)
    a=[values[c] for c in value.rstrip(".")]
    return sum(-v if i+1<len(a) and v<a[i+1] else v for i,v in enumerate(a))


def histories(name):
    parent=ROOT/"RECURRENCE_HISTORIES"
    rec=next(r for r in json.loads((parent/"receipt.json").read_bytes()) if r["author"]==name)
    raw=(parent/(name+".html")).read_bytes()
    assert rec["language"]=="la" and sha256(raw).hexdigest()==rec["sha256"]
    body=raw.decode().split('id="mw-content-text"',1)[1].split('class="printfooter"',1)[0]
    # Exclude navigation before the first original chapter, as well as editorial apparatus.
    matches=re.split(r"<h[23][^>]*>(.*?)</h[23]>",body,flags=re.S)
    assert len(matches)==2*END[name]+1
    for i,(title,section) in enumerate(zip(matches[1::2],matches[2::2]),1):
        t=re.sub("<[^>]+>","",title).strip()
        assert (int(t) if t.isdecimal() else roman(t))==i
        paragraphs=re.findall(r"<p(?:\s[^>]*)?>(.*?)</p>",section,re.S)
        parts=[]
        for p in paragraphs:
            p=re.sub(r"<(sup|table|blockquote|ul|ol)\b[^>]*>.*?</\1>",BARRIER,p,flags=re.S|re.I)
            p=unescape(re.sub("<[^>]+>","",p)).strip()
            p=re.sub(r"\[\d+\]"," ",p)
            p=re.sub(r"\[[^\]]*\]|<[^>]*>|\.{3,}|…|†",BARRIER,p)
            if p:parts.append(p)
        yield str(i)," ".join(parts) if parts else BARRIER


def architecture():
    parent=ROOT/"ENTRY_AND_COLUMN_20261201"
    rec=next(r for r in json.loads((parent/"receipt.json").read_bytes()) if r["file"]=="vitruvius.xml")
    raw=(parent/"vitruvius.xml").read_bytes()
    assert sha256(raw).hexdigest()==rec["sha256"]
    body=ET.fromstring(raw).find(".//{*}body")
    def paragraph(node):
        name=node.tag.split("}")[-1]
        if name in {"add","del","foreign","gap","quote","l"}:return BARRIER
        if name in {"note","head"}:return " "
        return (node.text or "")+"".join(paragraph(c)+(c.tail or "") for c in node)
    for b in body.findall(".//{*}div[@subtype='book']"):
        yield "book"+b.get("n"),BARRIER
        for c in b.findall("./{*}div"):
            for s in c.findall("./{*}div"):
                p=s.findall("./{*}p")
                yield ".".join(x.get("n") for x in (b,c,s))," ".join(paragraph(v) for v in p) or BARRIER


def runs(name):
    spans=[];words=[];first=last=None;seen=set()
    for loc,text in (architecture() if name=="Vitruvius" else histories(name)):
        seen.add(loc)
        for segment in re.split("("+BARRIER+")",text):
            if not segment:continue
            if segment==BARRIER:
                if words:spans.append((first,last,words))
                first=last=None;words=[]
                continue
            for word in re.findall(r"[^\W\d_]+",segment.lower().replace("æ","ae").replace("œ","oe"),re.UNICODE):
                try:new=normalized_words(word)
                except ValueError:
                    if words:spans.append((first,last,words))
                    first=last=None;words=[]
                    continue
                if new:
                    if first is None:first=loc
                    last=loc;words.extend(new)
    if words:spans.append((first,last,words))
    return spans,len(seen)


def geometry():
    rows=[]
    for p in ordered_pages():
        rng=Random(seed_for("B3 source capacity width v1",p["page"]))
        for j in range(1,p["maximum"]+1):
            w=max(15,rng.randrange(55)) if j in p["ends"] or j==p["maximum"] else 55
            rows.append((p["page"],j,w))
    assert len(rows)==3360
    return rows


def consumption(stock,mode,layout,seed=None,encoder=None,trace=None):
    if seed is None:seed=seed_for("B3 Latin source-capacity dry run",mode)
    rng=Random(seed)
    if mode=="naibbe" and encoder is None:encoder=Naibbe(seed)
    code=CoordinateCode(); pos=0;line_count=0; emitted=0;discarded=0;completions=[]
    buffer=deque();prior=None;partial=0
    for page,j,width in layout:
        if page!=prior:
            discarded+=len(buffer);buffer.clear();prior=page
        rendered=0;n=0
        try:
            while rendered<width:
                if encoder:
                    if not buffer:
                        batch=[];size=0
                        while size<55:
                            if pos==len(stock):raise StopIteration
                            word=stock[pos];pos+=1;batch.append(word);size+=len(word)+(len(batch)>1)
                        buffer.extend(encoder.line(" ".join(batch)))
                    unit=buffer.popleft()
                else:
                    if pos==len(stock):raise StopIteration
                    word=stock[pos];pos+=1
                    unit,=code.line(word) if mode=="coordinate" else script_line(word,mode,rng)
                if n==0:first_width=len(unit)
                rendered+=len(unit)+(n>0);n+=1
        except StopIteration:
            partial=n
            break
        line_count+=1;emitted+=n;completions.append(pos)
        if trace is not None:trace[page,j]=(n,first_width)
    return dict(input_consumed=pos,complete_lines=line_count,rendered_words_on_complete_lines=emitted,
                partial_output_words=partial,unused_buffer=len(buffer),discarded_at_page_edges=discarded,
                cumulative_input_at_every_complete_line=completions)


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    names=("Vitruvius","Livy","Sallust","Caesar","Tacitus")
    pools={};info={};dups=defaultdict(list)
    for name in names:
        spans,units=runs(name)
        ls=[len(w) for _,_,w in spans]
        largest=max(range(len(ls)),key=ls.__getitem__)
        pools[name]=spans[largest][2]
        info[name]=dict(source_units=units,total=sum(ls),longest=max(ls),longest_index=largest,
                        runs=[[a,b,len(w)] for a,b,w in spans])
        for i,(_,_,w) in enumerate(spans):
            for j in range(len(w)-31):
                k=sha256(" ".join(w[j:j+32]).encode()).digest()
                dups[k].append((name,i,j))
    duplicate_windows=[v for v in dups.values() if len(v)>1]
    info["overlap"]=dict(repeated_32_word_windows=duplicate_windows,
                         cross_author=sum(len({p[0] for p in v})>1 for v in duplicate_windows))
    save("bodies.json",info)
    layout=geometry()
    for name in names:
        c={f:consumption(pools[name],f,layout) for f in MODES}
        save(name+".json",c)
        print(name,info[name]["total"],len(info[name]["runs"]),len(pools[name]),
              [(f,r["complete_lines"],r["input_consumed"]) for f,r in c.items()],flush=True)
    lengths=sorted(map(len,pools.values()),reverse=True)
    common=lengths[2]
    windows={n:dict(overlapping=sum(max(0,w-common+1) for _,_,w in info[n]["runs"]),
                    disjoint=sum(w//common for _,_,w in info[n]["runs"])) for n in names}
    save("capacity.json",dict(three_author_maximum_input_words=common,by_work=windows,
          layout_sha256=sha256(json.dumps(layout,separators=(",",":")).encode()).hexdigest(),
          length_by_minimum_authors={i+1:v for i,v in enumerate(lengths)}))
    print("three-author word budget",common,"cross-author duplicate spans",info["overlap"]["cross_author"])


if __name__=="__main__":main()
