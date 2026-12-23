"""Independent streaming source and exact-fraction score checks for E2364."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
import json
import re
import sys
import unicodedata
from xml.parsers import expat
from zipfile import ZipFile

from tools.john_concordance import ARCHIVE, manuscript
from tools.concordance_gap_score import OUT


def stream(book,sites=(),counts=None):
    if sites and book=="05" and not (OUT/"graded.json").is_file():
        raise ValueError("Released audit only")
    tags = []
    omit = 0
    location = verse = None
    stack = []
    no = Counter()
    skipped = set()
    surfaces,records = defaultdict(set),defaultdict(list)
    vocab,answers = {},{}
    observed=Counter()
    def start(raw,attrs):
        nonlocal omit,location,verse
        t = raw.rsplit(":",1)[-1]
        skip = t in ("note","fw") or (t=="rdg" and attrs.get("type")!="orig")
        tags.append((t,skip))
        if t=="w" and any(k=="body" for k,_ in tags):
            observed["raw_body_words"]+=1
        if stack and t!="lb":
            stack[-1][0]=False
        omit+=int(skip)
        if omit or not any(k=="body" for k,_ in tags):
            return
        if t=="ab":
            m=re.fullmatch(r"B04K([0-9]+)V([0-9]+)",attrs.get("n",""))
            if m:
                verse=tuple(map(int,m.groups()))
                no[verse]+=1
        if t=="pb":
            m=re.fullmatch(r"([0-9]+)(r|v)?",attrs.get("n",""))
            location=None if not m else int(m[1]) if m[2] else (int(m[1])+1)//2
            if verse:
                surfaces[verse].add(location)
        if t=="gap" and verse:
            skipped.add(verse)
        if t=="w" and verse:
            stack.append([True,[],len(tags)])
            observed["visited_numbered_words"]+=1
            surfaces[verse].add(location)
    def end(raw):
        nonlocal omit,verse
        t,skip=tags[-1]
        if not omit and stack and t=="w" and len(tags)==stack[-1][2]:
            ok,parts,_=stack.pop()
            form=unicodedata.normalize("NFC","".join("".join(parts).split()).casefold())
            if ok and form and all(c.isalpha() and unicodedata.name(c,"").startswith("GREEK ") for c in form):
                key=verse,len(records[verse])
                if key in sites:
                    answers[key]=sha256(form.encode()).hexdigest()
                records[verse].append(vocab.setdefault(form,len(vocab)+1))
        if t=="ab" and not omit:
            verse=None
        omit-=int(skip)
        tags.pop()
    def characters(data):
        if stack and not omit:
            stack[-1][1].append(data)
    parser=expat.ParserCreate()
    parser.StartElementHandler,parser.EndElementHandler,parser.CharacterDataHandler=start,end,characters
    with ZipFile(ARCHIVE) as z:
        parser.Parse(z.read("04_"+book+".xml"),True)
    result={v:(next(iter(surfaces[v])),rs) for v,rs in records.items() if v not in skipped and no[v]==1
            and len(surfaces[v])==1 and None not in surfaces[v] and len(rs)>=4}
    if counts is not None:
        observed.update(unique_numbered_addresses=len(no),plain_words_before_verse_filters=sum(map(len,records.values())),
                        retained_verses=len(result),retained_words=sum(len(x) for _,x in result.values()))
        for v in no:
            reason="duplicate" if no[v]!=1 else "gap" if v in skipped else "leaf" if (
                len(surfaces[v])!=1 or None in surfaces[v]) else "short" if len(records[v])<4 else "eligible"
            observed[reason]+=1
        counts.update(observed)
    return result,answers


def verify(rows,record):
    assert len(rows)==len({r["id"] for r in rows})==len({(tuple(r["verse"]),r["slot"]) for r in rows})
    assert all(r["interpolated"]!=r["rank"] and r["reference"] is not None for r in rows)
    passed=True
    failed={}
    for part in ("all","inside"):
        keep=[r for r in rows if part=="all" or r["inside"]]
        groups={r["leaf"] for r in keep}
        assert len(keep)>=25 and len(groups)>=6
        assert {str(g) for g in groups}|{"full"}==set(record["rows"][part])
        limits=[[],[],[]]
        for k,values in record["rows"][part].items():
            rs=[r for r in keep if str(r["leaf"])!=k]
            counts=Counter(r["leaf"] for r in rs)
            scores=[sum((F(1,len(counts)*counts[r["leaf"]]) for r in rs if r[field]==r["reference"]),F(0))
                    for field in ("interpolated","rank","wrong")]
            a,b,c=scores
            assert [a,b,c,a-b,a-c]==list(map(F,values))
            for col,v,threshold in zip(limits,(a,a-b,a-c),(F(1,2),F(3,20),F(1,4))):
                col.append(v>=threshold)
        passed &= all(all(col) for col in limits)
        failed[part]=[name for name,col in zip(("accuracy","gain_rank","gain_wrong"),limits) if not any(col)]
    assert failed==record["failed"]
    assert record["decision"]==("support" if passed else "clear_failure" if any(failed.values()) else "inconclusive")


def audit(released=False):
    read=lambda n:json.loads((OUT/(n+".json")).read_bytes())
    for b in ["03","01","05"]:
        frozen=read("forecasts_"+b) if b!="03" else []
        sites={(tuple(r["verse"]),r["slot"]) for r in frozen} if b=="01" or (b=="05" and released) else set()
        tape,refs=stream(b,sites)
        assert tape==manuscript(b)
        for r in frozen:
            v=tuple(r["verse"])
            assert (tape[v][0],tape[v][1][r["slot"]])==(r["leaf"],r["id"])
        if sites:
            rs=[dict(r,reference=refs[tuple(r["verse"]),r["slot"]]) for r in frozen]
            assert rs==read("calibration" if b=="01" else "graded")
            verify(rs,read("calibration_score" if b=="01" else "score"))
        for key in ("rank","interpolated") if frozen else ():
            verify([dict(r,reference=r[key]) for r in frozen],read("control_"+b+"_"+key))
        print(b,len(tape),"verified verses;",len(refs),"verified references")


if __name__=="__main__":
    audit(sys.argv[1:]==["released"])
