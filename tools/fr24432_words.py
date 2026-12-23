"""Historical fr.24432 TEI inventory and held-work descriptive join control."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from xml.etree import ElementTree as ET
import hashlib
import json
import re
from zipfile import ZipFile

SOURCE = Path("literature/sources/fr24432/tei.xml")
OUT = Path("results/feasibility/fr24432")
XMLID = "{http://www.w3.org/XML/1998/namespace}id"
PUNCT = "•.,;:/!?()«»"
UNCERTAIN = {"add","del","surplus","supplied","unclear","damage","gap","space",
             "retrace","figure","label","note","fw"}
EXCLUDE = {"incipit","explicit","internalIncipit","insertion","toc","blankSpace"}


@dataclass
class Line:
    folio: str
    hand: str
    before: str
    rend: str
    tokens: list
    bad: bool


def render(unit, context, expansion):
    folio, hand = context
    before, rend = "new", ""
    pieces, rows = [], []
    bad = False
    def flush():
        nonlocal bad
        string = "".join(t for t,_ in pieces)
        marks = "".join(("1" if a else "0")*len(t) for t,a in pieces)
        tokens = [(m.group().strip(PUNCT), "1" in marks[m.start():m.end()])
                  for m in re.finditer(r"\S+",string)]
        rows.append(Line(folio,hand,before,rend,tokens,bad))
        pieces.clear()
        bad = False

    def walk(e, marked=False):
        nonlocal hand,folio,before,rend,bad
        if e.tag == "choice":
            opts = tuple(c.tag for c in e)
            if opts == ("abbr","expan"):
                walk(e[1 if expansion else 0],True)
            elif opts in (("orig","reg"),("sic","corr"),("sic","supplied")):
                walk(e[0],marked)
            else:
                bad=True
                if len(e):
                    walk(e[0],marked)
            return
        if e.tag in UNCERTAIN:
            bad=True
            # Keep physical milestones but discard wording from uncertain edits.
            for sub in e.iter():
                if sub.tag in {"lb","pb","handShift"}:
                    walk(sub)
                    bad=True
            return
        if e.tag=="lb":
            flush()
            before,rend=e.get("break","yes"),e.get("rend","")
            return
        if e.tag in {"pb","handShift"}:
            if any(t.strip() for t,_ in pieces):
                bad=True
            if e.tag=="pb":
                folio=e.get("n")
            else:
                hand=e.get("scribeRef")
            return
        if e.text:
            pieces.append((e.text,marked))
        for c in e:
            walk(c,marked)
            if c.tail:
                pieces.append((c.tail,marked))
    walk(unit)
    flush()
    return rows


def corpus(body):
    units=[]
    folio=hand=None
    def visit(e,work=None,excluded=False):
        nonlocal folio, hand
        if e.tag=="div":
            if e.get("type")=="text":
                work=e.get(XMLID)
            excluded |= e.get("type") in EXCLUDE
        excluded |= e.tag in UNCERTAIN
        if e.tag=="pb":
            folio=e.get("n")
        elif e.tag=="handShift":
            hand=e.get("scribeRef")
        if work and not excluded and e.tag in ("p","l"):
            written=render(e,(folio,hand),False)
            expanded=render(e,(folio,hand),True)
            units.append((work,"prose" if e.tag=="p" else "verse",e.get(XMLID),written,expanded))
            # Propagate material transitions to the next unit once.
            folio,hand=written[-1].folio,written[-1].hand
            return
        for c in e:
            visit(c,work,excluded)
    visit(body)
    return units


def calculate(units):
    lex=defaultdict(set)
    forms=defaultdict(lambda:defaultdict(set))
    selected=defaultdict(lambda:defaultdict(set))
    with ZipFile(SOURCE.parent/"folio_metadata.xlsx") as workbook:
        strings=["".join(e.itertext()) for e in ET.fromstring(workbook.read("xl/sharedStrings.xml"))]
        pages={}
        for row in ET.fromstring(workbook.read("xl/worksheets/sheet1.xml")).findall(".//{*}row"):
            values={c.get("r")[0]:strings[int(v.text)] if c.get("t")=="s" else v.text
                    for c in row for v in c.findall("{*}v")}
            if values.get("A","").startswith("btv") and values.get("B")==values.get("C"):
                pages[values["D"]]=values["A"]
    page_pairs=defaultdict(lambda:defaultdict(set))
    junctions=defaultdict(list)
    sizes=defaultdict(Counter)
    hands=defaultdict(set)
    facs={"61r","295r","347v"}
    for work,genre,uid,lines,expanded in units:
        key=genre,work
        deck=sizes[key]
        deck["units"]+=1
        deck["written_internal_lb"]+=len(lines)-1
        deck["written_break_no"]+=sum(l.before=="no" for l in lines)
        deck["written_unmarked_break_no"]+=sum(l.before=="no" and not l.rend for l in lines)
        aligned=len(lines)==len(expanded) and all(
            (a.before,a.folio,a.hand)==(b.before,b.folio,b.hand) for a,b in zip(lines,expanded))
        for i,line in enumerate(lines):
            if line.hand:
                hands[key].add(line.hand)
            tokens=line.tokens
            if line.bad or not tokens or not line.hand:
                deck["empty_uncertain_or_no_hand_lines"]+=1
                continue
            divided_end=i+1<len(lines) and lines[i+1].before=="no"
            for j,(surface,abbr) in enumerate(tokens):
                if not surface or (j==0 and line.before=="no") or (j==len(tokens)-1 and divided_end):
                    continue
                lex[key].add(surface)
                if not aligned or expanded[i].bad or len(tokens)!=len(expanded[i].tokens):
                    continue
                word,expflag=expanded[i].tokens[j]
                if not word or abbr!=expflag:
                    continue
                forms[key][line.hand,word].add(abbr)
                if genre=="prose" and line.folio in facs and j==1:
                    selected[line.folio][line.hand,word].add(abbr)
                if genre=="prose" and line.folio in pages and j==1:
                    page_pairs[line.folio][work,line.hand,word].add(abbr)
            if i+1==len(lines):
                continue
            other=lines[i+1]
            if other.bad or not other.tokens or not other.tokens[0][0] or not tokens[-1][0]:
                continue
            if line.hand!=other.hand:
                continue
            # Very short lines whose boundary segment extends beyond this pair
            # cannot establish the entire written word or its abbreviation state.
            if ((len(tokens)==1 and line.before=="no") or
                (len(other.tokens)==1 and i+2<len(lines) and lines[i+2].before=="no")):
                deck["longer_chain_boundary"]+=1
                continue
            tail,left_abbr=tokens[-1]
            head,right_abbr=other.tokens[0]
            junctions[key].append((line.folio,other.folio,tail,head,other.before=="no",
                                   left_abbr,right_abbr,other.rend))
    detail={}
    totals=defaultdict(Counter)
    pooled=defaultdict(lambda:defaultdict(set))
    for key,deck in sorted(sizes.items()):
        genre,work=key
        train=set().union(*(v for (g,w),v in lex.items() if g==genre and w!=work))
        for hw,flags in forms[key].items():
            pooled[genre][hw].update(flags)
        cases=junctions[key]
        # Fixed next other-folio donor in edition order. Cache each run's successor.
        donors={}
        for i in range(len(cases)-1,-1,-1):
            j=(i+1)%len(cases)
            if cases[j][1]!=cases[i][0]:
                donors[i]=j
            elif j>i and cases[j][0]==cases[i][0] and j in donors:
                donors[i]=donors[j]
            else:
                donors[i]=next((k%len(cases) for k in range(i+1,i+len(cases))
                                if cases[k%len(cases)][1]!=cases[i][0]),None)
        outcomes=Counter()
        for i,(folio,nextfolio,tail,head,split,ab,br,rend) in enumerate(cases):
            cls=("split" if split else "complete")
            ab_status=ab or (split and br)
            category=cls+("_abbr" if ab_status else "_plain")
            hit=(tail+head) in train
            for group in (cls,category,cls+("_marked" if rend else "_unmarked")):
                outcomes[group+"_n"]+=1
                outcomes[group+"_hits"]+=hit
            j=donors[i]
            if j is not None and j!=i:
                assert cases[j][1]!=folio
                wrong=cases[j][3]
                outcomes["wrong_n"]+=1
                outcomes["wrong_hits"]+=tail+wrong in train
                outcomes["wrong_equal_head"]+=wrong==head
        totals[genre].update(outcomes)
        detail[genre+"/"+work]=dict(sizes=deck,hands=sorted(hands[key]),
                matched_hand_words=sum(len(v)==2 for v in forms[key].values()),counts=outcomes)
    compatible=[(f,*k) for f,v in page_pairs.items() for k,flags in v.items() if len(flags)==2]
    return dict(by_work=detail,join_totals=totals,metadata_only_second_word=dict(
          same_page_work_hand_word_cells=len(compatible),folios=sorted({p[0] for p in compatible}),
          works=sorted({p[1] for p in compatible}),hands=sorted({p[2] for p in compatible}),
          distinct_expanded_spellings=len({p[3] for p in compatible})),
          match_hand_word_across_works={
          g:sum(len(v)==2 for v in values.values()) for g,values in pooled.items()},
          second_group_mixed_by_selected_folio={
          f:sum(len(v)==2 for v in values.values()) for f,values in selected.items()})


if __name__=="__main__":
    raw=SOURCE.read_bytes()
    assert hashlib.md5(raw).hexdigest()=="06521032f0a060bbc901507efce434b4"
    root=ET.fromstring(raw)
    for el in root.iter():
        el.tag=el.tag.rsplit("}",1)[-1]
    body=root.find(".//body")
    units=corpus(body)
    result=calculate(units)
    result["raw_body_lb"]=dict(Counter("no" if e.get("break")=="no" else "other" for e in body.iter("lb")))
    result["source_sha256"]=hashlib.sha256(raw).hexdigest()
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"words.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf8")
    print(result["join_totals"],result["second_group_mixed_by_selected_folio"])
