"""Separate DOCX extraction, foil construction, local-overlap calculation and gate for E2368."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]


def book_text(path):
    with ZipFile(path) as z:
        tree=ET.fromstring(z.read("word/document.xml"))
    chunks=defaultdict(list)
    pos=None
    for para in tree.iter("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p"):
        text="".join(x.text or "" for x in para.iter("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t")).strip().lower()
        m=re.fullmatch(r"folio ([0-9]+) verso \|\| folio ([0-9]+) recto",text)
        if m and int(m[2])==int(m[1])+1:
            pos=int(m[1])
            if pos in chunks:raise ValueError("Duplicate opening")
            chunks[pos]=[]
        elif "||" in text or "outside cover" in text or re.fullmatch(r"folio [0-9]+ (recto|verso)",text):
            pos=None
        elif pos is not None:
            chunks[pos]+=re.findall("[a-z]+",text)
    return {k:v for k,v in chunks.items() if len(v)>=48}


def foils(book):
    stocks={k:Counter(words) for k,words in book.items()}
    out={}
    for start in sorted(book):
        end=start+1
        if end not in book:continue
        wrong=[]
        for sign,x,y in [(1,start,end),(-1,end,start)]:
            def similarity(other):
                keys=stocks[x].keys()|stocks[other].keys()
                return F(sum(min(stocks[x][word],stocks[other][word]) for word in keys),
                         sum(max(stocks[x][word],stocks[other][word]) for word in keys))
            actual=similarity(y)
            candidates=[]
            for other in book:
                difference=abs(len(book[y])-len(book[other]))
                if other==x or not 2<=abs(y-other)<=8 or difference>max(48,len(book[y])//2):continue
                sim=similarity(other)
                if sim>=actual:candidates.append((sim,difference,abs(other-y),sign*other))
            if candidates:
                alt=sign*min(candidates)[3]
                wrong.append([x,alt] if sign==1 else [alt,x])
        if wrong:out[str(start)]=wrong
    return out


def avg(values):
    vals=list(values);return sum(vals,F(0))/len(vals)


def compute(words,cases):
    def value(k,j):
        a,b=words[k][-48:],words[j][:48]
        intersections=[sum(word in set(v) for word in set(u))
                       for u,v in ((a[24:],b[:24]),(a[:24],b[:24]),(a[24:],b[24:]),(a[:24],b[24:]))]
        return 3*intersections[0]-sum(intersections[1:])
    rows=[];strata=[[],[]];scores=[]
    for key in sorted(cases,key=int):
        a=int(key)
        true=value(a,a+1)
        ds=[true-value(x,y) for x,y in cases[key]]
        rows.append(ds)
        win=avg(F(2 if v>0 else 1 if v==0 else 0,2) for v in ds)
        scores.append(win);strata[(a//8)%2].append(win)
    means=list(map(avg,strata));total=avg(scores)
    return dict(deltas=rows,overall=str(total),strata=list(map(str,means)),passes_absolute=5*total>=3 and min(means)*2>=1)


def audit():
    panels=json.loads((ROOT/"results/E2368/calibration.json").read_bytes())
    for title,p in panels.items():
        words=book_text(ROOT/"literature/raw/FOLGER_PAGE_ORDER"/(title+".docx"))
        cases=foils(words)
        if cases!=p["contests"]:raise ValueError("Wrong alternative openings")
        good=compute(words,cases)
        reverse=compute({k:list(reversed(v)) for k,v in words.items()},cases)
        if good!=p["correct"] or reverse!=p["reverse"]:raise ValueError("True/reverse mismatch")
        scores=[];passed=0
        for seed,row in enumerate(p["draws"]):
            mixed={}
            for k,v in words.items():
                tagged=[(sha256(("E2368|%s|%d|%d|%d"%(title,seed,k,i)).encode()).hexdigest(),x)
                        for i,x in enumerate(v)]
                mixed[k]=[x for _,x in sorted(tagged)]
            check=compute(mixed,cases)
            if check!=row:raise ValueError(f"Shuffle mismatch at {seed}")
            scores.append(F(check["overall"]));passed+=check["passes_absolute"]
        if len(scores)!=200:raise ValueError("Missing shuffles")
        threshold=sorted(scores)[189]
        passed_gate=good["passes_absolute"] and F(good["overall"])>threshold and not reverse["passes_absolute"] and passed<=10
        if str(threshold)!=p["p95"] or passed!=p["false_positive_count"] or passed_gate!=p["passes"]:
            raise ValueError("Control gate discrepancy")
        print(title,len(cases),"seams independently reproduced for all 202 panels:",passed_gate,flush=True)


if __name__=="__main__":
    audit()
