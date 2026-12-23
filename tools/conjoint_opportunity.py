"""Inventory intact eligible page triples and known recipe-book opening boundaries."""
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path
import re
import sqlite3
import xml.etree.ElementTree as ET
from zipfile import ZipFile
from tools.f49_tally import DATABASE, MANIFEST, ROOT

QUIRES={1:(1,8),2:(9,16),3:(17,24),4:(25,32),5:(33,40),6:(41,48),7:(49,56),13:(75,84),20:(103,116)}


def cases():
    manifest=json.loads(MANIFEST.read_bytes())
    def admitted(n):
        return manifest.get("f"+str(n),{}).get("split") in ("train","validation")
    triples=[]
    for q,(start,end) in QUIRES.items():
        for n in range(start,(start+end)//2+1):
            conjoint=start+end-n
            if n+1!=conjoint and all(admitted(k) for k in (n,n+1,conjoint)):
                triples.append((q,n,conjoint,n+1))
    return triples,manifest


def count_words():
    triples,ms=cases()
    with sqlite3.connect(DATABASE.as_uri()+"?mode=ro",uri=True) as db:
        def readable(raw):
            return sum(bool(re.fullmatch("[a-z]+",v)) for v in json.loads(raw)["segments"])
        db.create_function("readable",1,readable)
        def mask(raw):
            r=json.loads(raw)
            omit=r["invalid_locus"] or "truncated" in r["flags"] or "linked_fragment" in r["line_analysis_exclusions"]
            return "".join("1" if not omit and re.fullmatch("[a-z]+",v) else "0" for v in r["segments"])
        db.create_function("readable_mask",1,mask)
        sizes=[]
        edge_counts=[]
        for q,*leaves in triples:
            for n,side in zip(leaves,"vrr"):
                g="f"+str(n)
                assert g+side in ms[g]["pages"]
                for witness in ("IT","ZL"):
                    num,=db.execute("""SELECT COALESCE(SUM(readable(record_json)),0) FROM loci
                        WHERE page=? AND folio_group=? AND split=? AND source_id=? AND locus_type='P0'""",
                        (g+side,g,ms[g]["split"],witness)).fetchone()
                    sizes.append(num)
                    masks=db.execute("""SELECT readable_mask(record_json) FROM loci WHERE page=? AND
                        folio_group=? AND split=? AND source_id=? AND locus_type='P0'
                        ORDER BY CAST(json_extract(record_json,'$.locus_number') AS INTEGER)""",
                        (g+side,g,ms[g]["split"],witness))
                    bits="".join(r[0] for r in masks)
                    edge=bits[-48:] if side=="v" else bits[:48]
                    if len(edge)!=48:
                        raise ValueError("Short edge window")
                    edge_counts.extend([edge[:24].count("1"),edge[24:].count("1")])
    return {"triples_by_quire":dict(Counter(t[0] for t in triples)),"minimum_readable_words":min(sizes),
            "minimum_readable_of_24_edge_slots":min(edge_counts)}


def openings(path):
    ns="{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    with ZipFile(path) as z:
        root=ET.fromstring(z.read("word/document.xml"))
    current=None
    blocks={}
    for el in root.iter(ns+"p"):
        line="".join(el.itertext()).strip()
        if "||" in line or "outside cover" in line.lower() or re.fullmatch(r"folio \d+ (recto|verso)",line,re.I):
            m=re.fullmatch(r"folio (\d+) verso \|\| folio (\d+) recto",line,re.I)
            current=None
            if m and int(m[2])==int(m[1])+1:
                current=int(m[1])
                if current in blocks:
                    raise ValueError("Duplicated spread label")
                blocks[current]=[]
            continue
        if current is not None:
            blocks[current].extend(re.findall("[a-z]+",line.lower()))
    return blocks


def whole_opening_similarity(a,b):
    return Fraction(sum((a&b).values()),sum((a|b).values()))


def matched_alternatives(blocks):
    stocks={k:Counter(v) for k,v in blocks.items() if len(v)>=48}
    result={}
    for k,a in stocks.items():
        if k+1 not in stocks:
            continue
        b=stocks[k+1]
        true=whole_opening_similarity(a,b)
        options=[]
        for j,other in stocks.items():
            if j!=k and 2<=abs(j-k-1)<=8 and abs(other.total()-b.total())<=max(48,b.total()//2):
                affinity=whole_opening_similarity(a,other)
                if affinity>=true:
                    options.append((affinity-true,abs(other.total()-b.total()),abs(j-k-1),j))
        if options:
            result[k]=min(options)[-1]
    return result


if __name__=="__main__":
    print(count_words())
    for path in sorted((ROOT/"literature/raw/FOLGER_PAGE_ORDER").glob("*.docx")):
        blocks=openings(path)
        eligible={k for k,v in blocks.items() if len(v)>=48}
        print(path.name,len(blocks),len(eligible),sum(k+1 in eligible for k in eligible),len(matched_alternatives(blocks)))
