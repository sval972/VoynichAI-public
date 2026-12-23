"""Rebuild answers using Expat's start-element stream and score by explicit swaps."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
import json
import re
import unicodedata
from xml.parsers import expat

from tools.anonymous_saga import RAW, TARGET
from tools.menota_headwords import DECLARATIONS
from tools.saga_lexicon_gate import OUT


@lru_cache(maxsize=1)
def audit_table():
    # Let Expat apply XML declaration order and resolve numeric references.
    mapping = {"amp":"&","lt":"<","gt":">","quot":'"',"apos":"'"}
    def declaration(name,parameter,value,*args):
        if not parameter:
            mapping.setdefault(name,value)
    parser = expat.ParserCreate()
    parser.EntityDeclHandler = declaration
    parser.Parse(b"<!DOCTYPE audit ["+DECLARATIONS.read_bytes()+b"]><audit/>",True)
    return mapping


def audited_lemma(lemma):
    if lemma is None:
        return None
    tokens = re.split("(«[^»]+»)",lemma)
    text = "".join(audit_table()[t[1:-1]] if t.startswith("«") else t for t in tokens)
    return unicodedata.normalize("NFC",text.casefold().strip()) or None


def extract(sites):
    source = json.loads((RAW/(TARGET+".json")).read_bytes())["data"]
    # Literalize named character references without loading a DTD.
    source = re.sub(r"<!DOCTYPE\s+TEI\s*\[.*?\]\s*>","",source,count=1,flags=re.S)
    source = re.sub(r"&([A-Za-z_][\w.:-]*);",lambda m:m[0] if m[1] in
                    {"lt","gt","amp","quot","apos"} else "«"+m[1]+"»",source)
    inside = False
    page = None
    counts = Counter()
    values = {}
    def opening(name,attributes):
        nonlocal inside,page
        tag = name.split(":")[-1]
        if tag=="body":
            inside = True
        if inside and tag=="pb" and attributes.get("ed")=="ms":
            page = attributes.get("n")
        if inside and tag=="w" and page is not None:
            site = (page,counts[page])
            counts[page] += 1
            if site in sites:
                lemma = audited_lemma(attributes.get("lemma"))
                values[site] = sha256(lemma.encode("utf8")).hexdigest() if lemma else None
    def closing(name):
        nonlocal inside
        if name.split(":")[-1]=="body":
            inside = False
    parser = expat.ParserCreate()
    parser.StartElementHandler,parser.EndElementHandler = opening,closing
    parser.Parse(source,True)
    assert set(values)==sites
    return values


def verify(data,record):
    limits = []
    assert len(data)==len({(r["identity"],r["group"]) for r in data})
    assert set(record["rows"])=={"full",*(r["group"] for r in data)}
    for omit,out in record["rows"].items():
        groups = defaultdict(list)
        for r in data:
            if r["group"]!=omit:
                groups[r["identity"]].append(r)
        a = f = m = F(0)
        def band(n):
            return (n>1)+(n>4)
        for k,rs in groups.items():
            choices = [other[0]["prediction"] for other in groups.values() if band(len(other))==band(len(rs))]
            scale = len(rs)*len(groups)
            for row in rs:
                truth = row["truth"]
                a += F(int(truth==row["prediction"]),scale)
                f += F(choices.count(truth),len(choices)*scale)
                m += F(int(truth is None),scale)
        assert (a,f,m)==tuple(map(F,out))
        limits.append((a,a-f,m))
    if max(r[2] for r in limits)>F(1,10):
        label = "unassessable"
    elif min(a for a,g,m in limits)>=F(1,2) and min(g-m for a,g,m in limits)>=F(1,4):
        label = "support"
    elif max(a+m for a,g,m in limits)<F(1,2) or max(g+m for a,g,m in limits)<F(1,4):
        label = "clear_failure"
    else:
        label = "inconclusive"
    assert label==record["decision"]
    return label


def main():
    read = lambda name: json.loads((OUT/(name+".json")).read_bytes())
    for name in ["positive","offset"]:
        print(name,verify(read(name),read(name+"_score")))
    if (OUT/"graded.json").exists():
        graded = read("graded")
        frozen = read("forecasts")
        assert frozen==[dict(r,truth=None) for r in graded]
        refs = extract({(r["page"],r["index"]) for r in frozen})
        assert all(r["truth"]==refs[r["page"],r["index"]] for r in graded)
        print("Independent target reference and score",verify(graded,read("score")))


if __name__=="__main__":
    main()
