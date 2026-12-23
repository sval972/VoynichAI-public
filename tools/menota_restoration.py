"""Recover candidate abbreviations from unexpanded written vocabulary."""
from collections import Counter, defaultdict
from pathlib import Path
import json
import re
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/"literature/raw/menota_selection_20261125"
BOOKS=("HolmPerg-34-4to-MLB","AM-302-fol")
TRAIN="AM-242-fol"


def tag(node):
    return node.tag.rsplit("}",1)[-1]


def units(text):
    # Named Menota entities remain distinct literal units. Decode no external DTD.
    text=text or ""
    parts=re.findall(r"«[\w.:-]+»|[^\W\d_]",text)
    return tuple(parts) if "".join(parts)==text else None


def layer(word,name):
    found=[n for n in word.iter() if tag(n)==name]
    return found[0] if len(found)==1 else None


def simple(node):
    return units(node.text) if node is not None and not len(node) else None


def marked(node,element):
    if node is None or len(node)!=1 or tag(node[0])!=element or len(node[0]):
        return None
    left,mid,right=units(node.text),units(node[0].text),units(node[0].tail)
    if None in (left,mid,right) or not mid or not (left or right):
        return None
    return left,mid,right


def words(book):
    if book==TRAIN:
        source=(ROOT/"data/raw/E012_sources/AM-242-fol.xml").read_text(encoding="utf8")
    elif book in BOOKS:
        obj=json.loads((RAW/(book+".json")).read_bytes())
        assert obj["documentId"]==book
        source=obj["data"]
    else:
        raise ValueError("Unknown source")
    source=re.sub(r"<!DOCTYPE\s+TEI\s*\[.*?\]\s*>","",source,count=1,flags=re.S)
    source=re.sub(r"&([A-Za-z_][\w.:-]*);",lambda m:m[0] if m[1] in
                  {"amp","lt","gt","apos","quot"} else "«"+m[1]+"»",source)
    root=ET.fromstring(source)
    body=next(n for n in root.iter() if tag(n)=="body")
    leaf=None
    for node in body.iter():
        if tag(node)=="pb" and node.get("ed")=="ms":
            page=re.fullmatch(r"(\d+)[rv]?",node.get("n",""))
            leaf=int(page[1]) if page else None
        if leaf is not None and tag(node)=="w":
            yield leaf,node


def observe(book,*,answers=False,parity=0):
    stock=defaultdict(set)
    cases={}
    for leaf,word in words(book):
        fac=layer(word,"facs")
        if parity is not None and leaf%2!=parity:
            form=simple(fac)
            if form:
                stock[form].add(leaf)
        else:
            span=marked(fac,"am")
            if span and span[1]==("«bar»",):
                left,_,right=span
                frame=left,right
                if frame not in cases:
                    truth=None
                    if answers:
                        expansion=marked(layer(word,"dipl"),"ex")
                        if expansion and (expansion[0],expansion[2])==frame:
                            truth=expansion[1]
                    cases[frame]=(leaf,truth)
    return stock,cases


def forecasts(stock,cases):
    candidates=defaultdict(dict)
    for word,leaves in stock.items():
        for i in range(len(word)):
            for j in range(i+1,min(i+3,len(word))+1):
                frame=word[:i],word[j:]
                if frame in cases:
                    candidates[frame][word[i:j]]=len(leaves)
    calls={}
    for frame,options in candidates.items():
        maximum=max(options.values())
        winners=[value for value,n in options.items() if n==maximum]
        if len(winners)==1:
            calls[frame]=winners[0]
    return calls


def stratum(frame):
    left,right=frame
    return "initial" if not left else "terminal" if not right else "internal"


def design(book):
    stock,cases=observe(book)
    calls=forecasts(stock,cases)
    totals=Counter(stratum(f) for f in calls)
    choices=Counter(calls.values())
    return {"frames":len(cases),"calls":len(calls),"different_calls":len(choices),
            "leaves_with_calls":len({cases[f][0] for f in calls}),
            "nonmodal_calls":len(calls)-max(choices.values(),default=0),"positions":dict(totals)}


if __name__=="__main__":
    for b in (TRAIN,*BOOKS):
        print(b,design(b))
