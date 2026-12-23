"""Independent, answer-blind reconstruction from both TEI editions."""
from collections import Counter, defaultdict
from fractions import Fraction
import json
import re
import sys
from xml.parsers import expat

import numpy as np

from tools.anonymous_saga import DONOR, RAW, TARGET
from tools.saga_lexicon_audit import audited_lemma as lexeme
from tools.saga_lexicon_gate import OUT, check_sources, encode

VISIBLE = [i for i in range(33) if i not in (9,16,23)]


def parse(book):
    xml = json.loads((RAW/(book+".json")).read_bytes())["data"]
    xml = re.sub(r"<!DOCTYPE\s+TEI\s*\[.*?\]\s*>","",xml,count=1,flags=re.S)
    xml = re.sub(r"&(?!amp;|lt;|gt;|apos;|quot;)([\w.:-]+);",r"«\1»",xml)
    sheets = defaultdict(list)
    stack = []
    body = False
    page = None
    def opening(name,attrs):
        nonlocal page,body
        name = name.split(":")[-1]
        if name=="body":
            body = True
        if body and name=="pb" and attrs.get("ed")=="ms":
            page = attrs["n"]
        if body and name=="w" and page:
            entry = dict(forms=[],fac=0,answer=lexeme(attrs.get("lemma")) if book==DONOR else None)
            sheets[page].append(entry)
            stack.append(entry)
        if name=="facs":
            for e in stack:
                e["forms"].append([])
                e["fac"] += 1
    def close(name):
        nonlocal body
        name = name.split(":")[-1]
        if name=="facs":
            for e in stack:
                e["fac"] -= 1
        if body and page and name=="w":
            stack.pop()
        if name=="body":
            body = False
    def chars(text):
        for entry in stack:
            if entry["fac"]:
                entry["forms"][-1].append(text)
    parser = expat.ParserCreate()
    parser.StartElementHandler,parser.EndElementHandler,parser.CharacterDataHandler = opening,close,chars
    parser.Parse(xml,True)
    numbers = {}
    for records in sheets.values():
        for i,e in enumerate(records):
            form = ""
            if len(e["forms"])==1 and (book==DONOR or i%33 in VISIBLE):
                form = "".join("".join(e["forms"][0]).split()).casefold()
            records[i] = (numbers.setdefault(form,len(numbers)+1) if form else 0,e["answer"])
    return sheets


def signatures(sheets,step):
    ids,windows = [],[]
    for p,rs in sheets.items():
        tokens = np.array([w for w,_ in rs],dtype=np.int32)
        if len(tokens)<33:
            continue
        arr = np.lib.stride_tricks.sliding_window_view(tokens,33)[::step]
        windows.append(arr)
        ids.extend((p,j*step) for j in range(len(arr)))
    matrix = np.concatenate(windows,axis=0)
    features = np.stack([(matrix[:,i]!=0)&(matrix[:,i]==matrix[:,j])
                         for k,i in enumerate(VISIBLE) for j in VISIBLE[k+1:]],axis=1)
    return ids,features


def audit(folder=OUT):
    check_sources()
    donor,target = parse(DONOR),parse(TARGET)
    source,sigs = signatures(donor,1)
    query,tests = signatures(target,33)
    sizes = sigs.sum(axis=1)
    columns = np.ascontiguousarray(sigs.T)
    common = Counter(y for rs in donor.values() for _,y in rs if y)
    top = set(sorted(common,key=lambda y:(-common[y],y))[:20])
    seed = []
    for coord,bits in zip(query,tests):
        if bits.sum()<5:
            continue
        hits = columns[bits].sum(axis=0)
        union = sizes+bits.sum()-hits
        if not np.any((hits>=5)&(100*hits>=65*union)):
            continue
        two = np.argpartition(hits/union,-2)[-2:]
        first,second = sorted(two,key=lambda k:Fraction(int(hits[k]),int(union[k])),reverse=True)
        gap = Fraction(int(hits[first]),int(union[first]))-Fraction(int(hits[second]),int(union[second]))
        if hits[first]<5 or 100*hits[first]<65*union[first] or gap<Fraction(15,100):
            continue
        d,j = source[first]
        ys = [donor[d][j+i][1] for i in (9,16,23)]
        if all(ys) and any(y not in top for y in ys):
            seed.append((*coord,d,j))
    design = json.loads((folder/"design.json").read_bytes())
    assert seed==[(r["page"],r["start"],r["donor_page"],r["donor_start"]) for r in design["seeds"]]
    blocked = {p[:-1] for p,i,q,j in seed}
    labels = defaultdict(set)
    for p,i,q,j in seed:
        for k in VISIBLE:
            x,y = target[p][i+k][0],donor[q][j+k][1]
            if x and y:
                labels[x].add(y)
    found = {}
    for p,rs in target.items():
        if p[:-1] in blocked:
            continue
        for i,(x,_) in enumerate(rs):
            if i%33 in VISIBLE and x in labels and len(labels[x])==1 and labels[x].isdisjoint(top):
                found.setdefault((x,p[:-1]),(p,i,encode(next(iter(labels[x])))))
    rows = json.loads((folder/"forecasts.json").read_bytes())
    assert all(r["truth"] is None for r in rows)
    assert list(found.items())==[((r["identity"],r["group"]),(r["page"],r["index"],r["prediction"])) for r in rows]
    print("Exact anonymous anchors:",len(seed),"exact forecasts:",len(found),"seed leaves excluded:",len(blocked))
    return seed,rows


if __name__=="__main__":
    audit(OUT/"normalization_revision" if sys.argv[1:]==["revision"] else OUT)
