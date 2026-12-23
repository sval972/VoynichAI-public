"""Admission-only comparison for both documentary alignments; no manuscript outcomes are scored."""
from collections import Counter, defaultdict
from functools import lru_cache
import gzip
from html import unescape
from hashlib import sha256
import json
from pathlib import Path
import re
import sqlite3
import unicodedata
from xml.etree import ElementTree

from tools import f1r_column_support as narrow
from tools.f1r_column_frames import assigned_group, first_triple, forecast, latin_forms
from tools.gallows_word_frames import DATABASE, ROOT

SIGNS = tuple("darofspbtInc")
COLUMNS = {"left":"abceopstxfgh", "right":"bcdfpqtuyghi"}


def units(word):
    # I denotes Landini's printed 'in' sequence occupying a single table cell.
    parts = re.findall(r"c[ktpf]h|ch|sh|ai*n|i{2,}n|in|[a-z]",word)
    if "".join(parts)!=word:
        return []
    return ["I" if s=="in" else s if s in SIGNS else "?" for s in parts]


def triple(word):
    return first_triple(units(word),SIGNS)


def normalized(s):
    return s.lower().replace("v","u").replace("j","i").replace("k","c").replace("w","uu")


@lru_cache(maxsize=1)
def reference_forms():
    path = ROOT/"results/preparation/20261123_ittb/train2/body.bin"
    if sha256(path.read_bytes()).hexdigest()!="219ab53807a4a02c97bc1851af2fd83ab514ddbfbc1274dfa75e6cc543cd4c7e":
        raise ValueError("Changed scholastic Latin reference")
    forms = set(latin_forms("pg227.txt"))
    with path.open(encoding="utf-8") as f:
        for line in f:
            cols = line.rstrip().split("\t")
            if len(cols)==10 and cols[0].isdigit() and re.fullmatch("[a-zA-Z]+",cols[1]):
                forms.add(normalized(cols[1]))
    return forms


def reference():
    result={}
    for side,letters in COLUMNS.items():
        cells=defaultdict(Counter)
        for f in reference_forms():
            got = triple(encode(f,letters))
            if got:
                a,b,c = got
                cells[a,c][b]+=1
        result[side] = cells
    return result


def contrasts():
    ref=reference()
    keys=ref["left"].keys() & ref["right"].keys()
    return {k for k in keys if None not in (p:=tuple(forecast(ref[s][k]) for s in COLUMNS)) and p[0]!=p[1]}


def encode(word, letters):
    inv = dict(zip(letters,SIGNS,strict=True))
    return "".join("in" if inv.get(c)=="I" else inv.get(c,"z") for c in word)


def vulgate_forms():
    out=set()
    for book in ("GEN","EXO","LEV","NUM","DEU"):
        path=ROOT/f"results/E055/v1/Latin_{book}_tokens.jsonl.gz"
        with gzip.open(path,"rt",encoding="utf-8") as fh:
            for line in fh:
                for word in json.loads(line)["tokens"]:
                    v=word["surface"]
                    if word["eligible"] and word["kind"]=="word" and re.fullmatch("[a-zA-Z]+",v):
                        out.add(normalized(v))
    folder=ROOT/"literature/raw/F1R_MSI/gospels"
    for item in json.loads((folder/"sources.json").read_bytes()):
        raw=(folder/item["file"]).read_bytes()
        if sha256(raw).hexdigest()!=item["sha256"]:
            raise ValueError("Changed Gospel text")
        text=raw.decode("cp1252")
        verses=re.findall(r"(?im)^\{\d+:\d+\}[ \t]*(.*?)<BR>",text)
        if len(verses)!=len(re.findall(r"\{\d+:\d+\}",text)) or len(verses)<600:
            raise ValueError("Incomplete verse extraction")
        for verse in verses:
            text=unescape(re.sub("<[^>]+>","",verse)).lower().replace(chr(230),"ae").replace(chr(339),"oe")
            out.update(normalized(w) for w in re.findall("[a-z]+",text))
    return out


def pliny_forms():
    p=ROOT/"literature/raw/F1R_MSI/pliny_perseus_lat2.xml"
    raw=p.read_bytes()
    if sha256(raw).hexdigest()!="113b3df1fa7efe9fbb337fac01aec07cee474ca533386c1b6f3332fd34251c37":
        raise ValueError("Changed Perseus edition")
    root=ElementTree.fromstring(raw)
    ns={"t":"http://www.tei-c.org/ns/1.0"}
    def prose(node):
        tag=node.tag.split("}")[-1]
        if tag in {"note","pb","milestone"}:
            return ""
        if tag in {"foreign","head"}:
            return " "
        return (node.text or "")+"".join(prose(c)+(c.tail or "") for c in node)
    forms=set()
    for book in root.findall(".//t:body//t:div[@subtype='book']",ns):
        if book.get("n") in {"1","16"}:
            continue
        for para in book.findall(".//t:p",ns):
            rawtext=unicodedata.normalize("NFD",prose(para).lower().replace(chr(230),"ae"))
            clean="".join(c for c in rawtext if not unicodedata.combining(c))
            forms.update(normalized(w) for w in re.findall(r"[a-z]+",clean))
    return forms


def support():
    cells=contrasts()
    cases={}
    for name,forms in (("Pliny",pliny_forms()),("Vulgate",vulgate_forms())):
        for side,letters in COLUMNS.items():
            panel=Counter()
            for form in forms:
                hit=triple(encode(form,letters))
                if hit and (key:=(hit[0],hit[2])) in cells:
                    panel[key]+=1
            cases[name,side]=panel
    with sqlite3.connect(DATABASE.as_uri()+"?mode=ro",uri=True) as db:
        forms=narrow.scoped_words(db,"validation",extractor=triple)
    native=Counter()
    groups=defaultdict(set)
    for word,locations in forms.items():
        a,_,c=triple(word)
        if (a,c) in cells:
            native[a,c]+=1
            groups[a,c].add(assigned_group(word,locations))
    print("Native disagreements",sum(native.values()),"forms",len(native),"frames",
          len(set().union(*groups.values())),"groups")
    for name,panel in cases.items():
        common={k for k,n in native.items() if n>=3 and panel[k]>=3}
        print(name,"shared cells with three forms",len(common),"native forms",sum(native[k] for k in common))
    for count in (1,2,3):
        common={k for k,n in native.items() if n>=3 and all(p[k]>=count for p in cases.values())}
        print("Every panel at least",count,"control forms:",len(common),"shared cells;",
              sum(native[k] for k in common),"native forms;",
              len(set().union(*(groups[k] for k in common))),"native groups")
    return native,cases


if __name__=="__main__":
    support()
