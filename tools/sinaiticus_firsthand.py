"""Produce candidates from one specified book without decoding any correction reading."""
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET

SOURCE = Path("downloads/sinaiticus_20261203/v105.xml")
ROOT = Path("results/preparation/20261203_sinaiticus")
BOOK = {"Revelation": "59", "Mark": "34"}


def collect(book):
    state = dict(verse=None, chapter=None, line=None, barrier=0)
    ledger, counts = [], Counter()
    def barrier(reason):
        state["barrier"] += 1
        counts[reason] += 1
    def text(value, rec):
        if rec is None or not value or not value.strip():
            return
        rec["raw"].append(value)
        letters = [c for c in unicodedata.normalize("NFC",value.lower()) if c.isalpha()]
        if any("GREEK" not in unicodedata.name(c,"") for c in letters):
            rec["bad"] = True
        if letters:
            if state["line"] is None:
                rec["bad"] = True
            rec["positions"].append(state["line"])
            rec["letters"].extend(letters)
    def visit(el, rec=None):
        tag = el.tag
        if tag in {"margin", "note", "ptr"}:
            return
        if tag == "app":
            readings = el.findall("rdg")
            main = [r for r in readings if r.get("type") == "main-corr"]
            if len(main) != 1:
                barrier("unresolved original branch")
                state["line"] = None
                if rec is not None: rec["bad"] = True
                return
            if main[0] is not readings[0]:
                barrier("original lacks default layout")
                state["line"] = None
            visit(main[0], rec)
            return
        if tag in {"pb","cb","lb"}:
            ident = el.get("id","")
            if tag == "lb" and ident.startswith("S-"):
                match = re.fullmatch(r"S-(\d+-\d+[rv])-(\d+)-(\d+)",ident)
                state["line"] = (match[1],int(match[2]),int(match[3])) if match else None
            else:
                state["line"] = None
            if tag != "lb" or not ident: barrier("page/column or unlocated line")
            return
        if tag in {"gap","supplied","unclear"}:
            barrier(tag)
            if rec is not None: rec["bad"] = True
            return
        if tag == "div" and el.get("type") == "chapter":
            state["chapter"] = el.get("n")
        if tag == "ab":
            state["verse"] = el.get("n")
            barrier("verse start")
        if tag == "handShift":
            barrier("hand shift")
            return
        is_word = tag == "w"
        if is_word:
            if rec is not None: raise ValueError("nested word")
            rec = dict(raw=[], letters=[], positions=[], bad=not el.get("n","").isdigit(), marks=[])
        if tag == "hi" and rec is not None:
            rec["marks"].append((len(rec["letters"]),el.get("rend")))
        text(el.text,rec)
        for child in el:
            visit(child,rec)
            text(child.tail,rec)
        if is_word:
            pp = rec["positions"]
            valid = (not rec["bad"] and bool(pp) and all(p is not None and p[:2] == pp[0][:2] for p in pp))
            if not valid: barrier("unassessable word")
            ledger.append(dict(index=len(ledger),verse=state["chapter"]+":"+state["verse"],
                n=el.get("n"), raw="".join(rec["raw"]), marks=rec["marks"],
                form="".join(rec["letters"]) if valid else None,
                start=pp[0] if pp else None,end=pp[-1] if pp else None,block=state["barrier"]))
            if not valid: barrier("after unassessable word")
    visit(book)
    return ledger,counts


def edit_one(a,b):
    if abs(len(a)-len(b)) > 1 or a==b: return False
    if len(a)==len(b): return sum(x!=y for x,y in zip(a,b))==1
    if len(a)>len(b): a,b=b,a
    i=next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),len(a))
    return a[i:]==b[i+1:]


def enumerate_candidates(rows):
    for i,row in enumerate(rows):
        if row["form"] is None: continue
        for k in (1,2,3):
            for gap in range(9):
                j=i+k+gap
                if j+k>len(rows) or rows[j+k-1]["block"]!=row["block"]: continue
                seq=rows[i:j+k]
                if any(r["form"] is None or r["start"][:2]!=row["start"][:2] for r in seq):continue
                a,b=tuple(r["form"] for r in seq[:k]),tuple(r["form"] for r in seq[-k:])
                tags=[]
                if a==b:tags.append("exact")
                elif max(sum(map(len,a)),sum(map(len,b)))>=3 and sum(x!=y for x,y in zip(a,b))==1:
                    if all(x==y or edit_one(x,y) for x,y in zip(a,b)):tags.append("edit")
                if k==1 and a!=b and min(len(a[0]),len(b[0]))>=2 and (
                        a[0].startswith(b[0]) or b[0].startswith(a[0])):tags.append("prefix")
                if tags:yield dict(left=i,right=j,k=k,gap=gap,classes=tags)


def main(name):
    tree=ET.parse(SOURCE)
    b=tree.find(".//div[@type='book'][@n='"+BOOK[name]+"']")
    rows, events=collect(b)
    pairs=list(enumerate_candidates(rows))
    private=SOURCE.parent/(name+"_firsthand.json.gz")
    out=json.dumps(dict(words=rows,pairs=pairs),ensure_ascii=True,separators=(",",":")).encode()
    compressed=gzip.compress(out,mtime=0)
    if private.exists() and private.read_bytes()!=compressed:raise ValueError("prior census differs")
    private.write_bytes(compressed)
    known=[r for r in rows if r["form"]]
    sheets={r["start"][0][:-1] for r in known}
    counts=dict(book=name,source_sha256=sha256(SOURCE.read_bytes()).hexdigest(),ledger_sha256=sha256(compressed).hexdigest(),
                original_words=len(rows),usable=len(known),leaves=len(sheets),faces=len({r["start"][0] for r in known}),
                pairs=len(pairs),class_counts=dict(Counter(t for p in pairs for t in p["classes"])),
                distinct_member_starts=len({i for p in pairs for i in (p["left"],p["right"])}),
                leaves_with_candidates=len({rows[p["left"]]["start"][0][:-1] for p in pairs}),barriers=dict(events))
    path=ROOT/(name+"_counts.json")
    raw=(json.dumps(counts,indent=2)+"\n").encode()
    if path.exists() and path.read_bytes()!=raw:raise ValueError("prior counts differ")
    path.write_bytes(raw)
    print(counts)


if __name__=="__main__":main(sys.argv[1])
