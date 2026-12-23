"""Independently extract first bar frames with SAX and verify stored call identities."""
from collections import Counter,defaultdict
from hashlib import sha256
import json
import re
from xml.parsers import expat
from tools.menota_restoration import ROOT,RAW,TRAIN,BOOKS


def code(value):
    return sha256(json.dumps(value,separators=(",",":")).encode("ascii")).hexdigest()


def split_units(s):
    tokens=[]
    i=0
    while i<len(s):
        if s[i]=="«":
            j=s.find("»",i+1)
            if j<0 or not re.fullmatch(r"[\w.:-]+",s[i+1:j]):
                return None
            tokens.append(s[i:j+1])
            i=j+1
        elif s[i].isalpha():
            tokens.append(s[i])
            i+=1
        else:
            return None
    return tuple(tokens)


def get_frames(book,answers):
    if book==TRAIN:
        src=(ROOT/"data/raw/E012_sources/AM-242-fol.xml").read_text(encoding="utf8")
    else:
        assert book in BOOKS
        src=json.loads((RAW/(book+".json")).read_bytes())["data"]
    start=src.index("<!DOCTYPE")
    end=start+re.search(r"\]\s*>",src[start:]).end()
    src=src[:start]+src[end:]
    src=re.sub(r"&([\w.:-]+);",lambda m:m[0] if m[1] in ("lt","amp","apos","gt","quot")
               else "«"+m[1]+"»",src)
    parser=expat.ParserCreate()
    result={}
    stack=[]
    leaf=None
    word=None
    active=None
    want={"facs","dipl"} if answers else {"facs"}
    def opened(name,attrs):
        nonlocal leaf,word,active
        name=name.split(":")[-1]
        stack.append(name)
        if "body" not in stack:
            return
        if name=="pb" and attrs.get("ed")=="ms":
            m=re.fullmatch(r"(\d+)[rv]?",attrs.get("n",""))
            leaf=int(m[1]) if m else None
        if name=="w":
            if word is not None:
                raise ValueError("Nested words")
            word={"leaf":leaf}
        if word is None:
            return
        if name in want:
            data={"chunks":["","",""],"phase":0,"children":0,"bad":name in word,"name":name}
            word[name]=data
            active=data
        elif active is not None:
            active["children"]+=1
            active["bad"] |= name!=("am" if active["name"]=="facs" else "ex") or active["children"]!=1
            active["phase"]=1
    def text(data):
        if active is not None:
            active["chunks"][active["phase"]]+=data
    def closed(name):
        nonlocal active,word
        name=name.split(":")[-1]
        if active is not None:
            if name==active["name"]:
                active=None
            elif name in ("am","ex"):
                active["phase"]=2
        if name=="w" and word is not None:
            def decode(k):
                part=word.get(k)
                if not part or part["bad"] or part["children"]!=1:
                    return None
                a,b,c=(split_units(v) for v in part["chunks"])
                return (a,b,c) if a is not None and b and c is not None and (a or c) else None
            fac=decode("facs")
            if word["leaf"] is not None and fac and fac[1]==("«bar»",):
                frame=(fac[0],fac[2])
                if frame not in result:
                    exp=decode("dipl") if answers else None
                    value=exp[1] if exp and (exp[0],exp[2])==frame else None
                    result[frame]=(word["leaf"],value)
            word=None
        assert stack.pop()==name
    parser.StartElementHandler=opened
    parser.EndElementHandler=closed
    parser.CharacterDataHandler=text
    parser.Parse(src,True)
    return result


def audit(released=False):
    folder=ROOT/"results/E2362"
    if released and not (folder/"graded.json").is_file():
        raise ValueError("Need completed released score")
    name="graded.json" if released else "predictions.json"
    saved=json.loads((folder/name).read_bytes())
    fit=get_frames(TRAIN,True)
    maps=defaultdict(Counter)
    for (a,b),(_,y) in fit.items():
        if y is None:
            continue
        pos="initial" if not a else "terminal" if not b else "internal"
        for key in [(),(pos,),(pos,a[-1:]),(pos,a[-1:],b[:1])]:
            maps[key][y]+=1
    def top(counts):
        return sorted(counts,key=lambda v:(-counts[v],v))[0]
    out={}
    for book in BOOKS:
        targets=get_frames(book,released)
        check={}
        for f,(leaf,y) in targets.items():
            if f in fit:
                continue
            a,b=f
            pos="initial" if not a else "terminal" if not b else "internal"
            prior=top(maps[(pos,)] or maps[()])
            forecast=prior
            for key in [(pos,a[-1:]),(pos,a[-1:],b[:1])]:
                if sum(maps[key].values())>=5:
                    forecast=top(maps[key])
            check[code(f)]=(leaf,pos,code(forecast),code(prior),None if y is None else code(y))
        reference={r["id"]:(r["leaf"],r["pos"],r["local"],r["baseline"],r["truth"]) for r in saved[book]}
        assert check==reference,book
        out[book]=len(check)
    return out


if __name__=="__main__":
    import sys
    print(audit(released=sys.argv[1:]==["released"]))
