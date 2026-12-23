"""Find a parallel passage using only the spacing of repeated written words."""
from collections import Counter, defaultdict
import json
import re
import xml.etree.ElementTree as ET

import numpy as np

from tools.menota_restoration import RAW, tag
from tools.menota_headwords import normalize as lexeme

DONOR = "AM-132-fol-Egils-saga"
TARGET = "Wolf-Aug-9-10-4to"
DECOY = "AM-132-fol-Bandamanna-saga"
RADIUS = 16
WIDTH = 2*RADIUS+1
HIDDEN = (9,16,23)


def pages(book, *, answer_sites=()):
    """Extract facsimile equality IDs. Target answers require a separate released call."""
    if book not in {DONOR, TARGET, DECOY}:
        raise ValueError(book)
    source = json.loads((RAW/(book+".json")).read_bytes())
    if source["documentId"] != book:
        raise ValueError("Wrong edition")
    xml = re.sub(r"<!DOCTYPE\s+TEI\s*\[.*?\]\s*>","",source["data"],count=1,flags=re.S)
    xml = re.sub(r"&([A-Za-z_][\w.:-]*);", lambda m: m[0] if m[1] in
                 {"amp","lt","gt","apos","quot"} else "«"+m[1]+"»",xml)
    root = ET.fromstring(xml)
    body, = (n for n in root.iter() if tag(n)=="body")
    sheets = {}
    vocabulary = {}
    page = None
    for n in body.iter():
        if tag(n)=="pb" and n.get("ed")=="ms":
            if n.get("n")==page and page is not None:
                continue
            page = n.get("n")
            if not page or page in sheets:
                raise ValueError("Absent or nonunique page number")
            sheets[page] = []
        if tag(n)!="w" or page is None:
            continue
        i = len(sheets[page])
        hidden = book==TARGET and i%WIDTH in HIDDEN
        spelling = None
        if not hidden:
            fac = [node for node in n.iter() if tag(node)=="facs"]
            if len(fac)==1:
                spelling = "".join("".join(fac[0].itertext()).split()).casefold()
        identity = vocabulary.setdefault(spelling,len(vocabulary)+1) if spelling else 0
        answer = lexeme(n.get("lemma")) if book!=TARGET or (page,i) in answer_sites else None
        sheets[page].append((identity,answer))
    return sheets


def pattern(words):
    positions = defaultdict(list)
    for i,token in enumerate(words):
        if i not in HIDDEN and token:
            positions[token].append(i)
    return {a*WIDTH+b for spots in positions.values() for i,a in enumerate(spots) for b in spots[i+1:]}


def windows(sheets, step):
    for page,records in sheets.items():
        for start in range(0,len(records)-WIDTH+1,step):
            window = records[start:start+WIDTH]
            yield page,start,[x[0] for x in window],tuple(window[i][1] for i in HIDDEN)


class Catalogue:
    def __init__(self, sheets):
        common = Counter(y for rows in sheets.values() for _,y in rows if y)
        self.common = set(sorted(common,key=lambda y:(-common[y],y))[:20])
        self.answers = []
        lengths = []
        indices = defaultdict(list)
        for page,start,words,answers in windows(sheets,1):
            i = len(self.answers)
            features = pattern(words)
            for f in features:
                indices[f].append(i)
            self.answers.append((page,start,answers))
            lengths.append(len(features))
        self.size = np.asarray(lengths,dtype=np.int32)
        self.indices = {f:np.asarray(v,dtype=np.int32) for f,v in indices.items()}

    def match(self, words):
        features = pattern(words)
        if len(features)<5:
            return None
        hits = np.zeros_like(self.size)
        for feature in features:
            indices = self.indices.get(feature)
            if indices is not None:
                hits[indices] += 1
        score = hits/(len(features)+self.size-hits)
        top = int(np.argmax(score))
        if hits[top]<5 or score[top]<0.65:
            return None
        best = score[top]
        score[top] = 0
        if best-score.max()<0.15:
            return None
        page,start,answers = self.answers[top]
        if None in answers or all(y in self.common for y in answers):
            return None
        return page,start,answers


def calls(catalogue, sheets, *, perturb=False):
    rows = []
    for page,start,words,_ in windows(sheets,WIDTH):
        if perturb:
            # A copied window acquires two unmatched forms at fixed off-centre positions.
            words[4],words[26] = -1,-2
        hit = catalogue.match(words)
        if hit:
            p,i,answers = hit
            rows.append(dict(page=page,start=start,donor_page=p,donor_start=i,
                             prediction=list(answers)))
    return rows


def geometry(rows):
    return dict(calls=len(rows),physical_leaves=len({re.sub("[rv]$","",r["page"]) for r in rows}),
                distinct_middle=len({r["prediction"][1] for r in rows}))


if __name__=="__main__":
    donor = pages(DONOR)
    catalogue = Catalogue(donor)
    for book in (DONOR,DECOY,TARGET):
        sheets = donor if book==DONOR else pages(book)
        rows = calls(catalogue,sheets,perturb=book==DONOR)
        print(book,"windows",sum(len(v)//WIDTH for v in sheets.values()),geometry(rows),
              "correct_locations" if book==DONOR else "",sum(r["page"]==r["donor_page"] and r["start"]==r["donor_start"] for r in rows) if book==DONOR else "")
