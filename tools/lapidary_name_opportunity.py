"""Count source-name transfer opportunities without retrieving any cross-caption evidence."""
from collections import Counter, defaultdict
from contextlib import closing
from hashlib import sha256
from html import unescape
from pathlib import Path
import re
import unicodedata

from tools.f49_tally import connect, MANIFEST
from tools.f58_column_opportunity import units
import json

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "literature/raw/MARGIN_COLUMN/lapidario_edition_index.html"
PANEL = {"cancro":"f72r3", "virgo":"f72v2", "libra":"f72v1", "escorpion":"f73r", "sagitario":"f73v"}
FORMULA = r"de la piedra (?:a que (?:llaman|dicen)|que ha nombre|que es llamada|que dicen) "
FUNCTION = {"de","del","la","el","los","las"}


def letters(s):
    return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if not unicodedata.combining(c))


def headings():
    words = defaultdict(list)
    sign = None
    for link in re.findall(r"<a\b[^>]*>(.*?)</a>",INDEX.read_text("utf8"),re.I|re.S):
        title = letters(" ".join(unescape(re.sub(r"<[^>]+>"," ",link)).split()))
        if title.startswith("ii.-"):
            break
        if title.startswith("del signo de "):
            sign = title[13:]
        elif sign and title and not title.startswith("prologo"):
            words[sign].append(title)
    return words


def agreement(page):
    split = json.loads(MANIFEST.read_bytes())
    group = page[:3]
    if split[group]["split"] not in {"train","validation"} or page not in split[group]["pages"]:
        raise ValueError("Development panel required")
    rows = defaultdict(dict)
    with closing(connect()) as db:
        for n,wit,raw in db.execute("""SELECT json_extract(record_json,'$.locus_number'),source_id,record_json
            FROM loci WHERE folio_group=? AND split=? AND page=? AND locus_type='Lz'
            AND source_id IN ('IT','ZL')""",(group,split[group]["split"],page)):
            r=json.loads(raw)
            seg=r["segments"]
            rows[int(n)][wit]=units(seg[0]) if len(seg)==1 and not r["invalid_locus"] else ()
    return [bool(row.get("IT")) and row.get("IT")==row.get("ZL") for _,row in sorted(rows.items())]


def names(titles):
    out=[]
    for title in titles:
        match=re.fullmatch(FORMULA+r"([a-z]+)",title)
        out.append(match[1] if match and match[1] not in FUNCTION else None)
    return out


def opportunity():
    h=headings()
    source={p:names(h[s]) for s,p in PANEL.items()}
    masks={p:agreement(p) for p in source}
    if any(len(v)!=30 or len(masks[p])!=30 for p,v in source.items()):
        raise ValueError("Complete single-sign panels required")
    summaries={}
    for layout in ("all", "forward","reverse"):
        visible={p:{n for n,ok in zip(v,masks[p] if layout!="reverse" else list(reversed(masks[p])),strict=True)
                    if n and (layout=="all" or ok)} for p,v in source.items()}
        fit=set.union(*(v for p,v in visible.items() if p.startswith("f72")))
        support=Counter(c for name in fit for c in set(name))
        summaries[layout]={"fit_distinct":len(fit),"held_names":[len(visible[p]-fit) for p in ("f73r","f73v")],
             "observable_with_two_correct_donors_per_letter":[sum(all(support[c]>=2 for c in n)
             for n in visible[p]-fit) for p in ("f73r","f73v")]}
    broad=defaultdict(list)
    for s in ("tauro","geminis","cancro","leon","virgo","libra","escorpion","sagitario"):
        for i,title in enumerate(h[s],1):
            m=re.match(FORMULA+r"(\w+)",title)
            if m and m[1] not in FUNCTION:
                broad[m[1]].append((s,30 if s=="leon" else i))
    return {"edition_sha256":sha256(INDEX.read_bytes()).hexdigest(),"single_word_counts":{p:sum(n is not None for n in vals) for p,vals in source.items()},
        "modern_reference_only":summaries,"directly_named_heads":sum(map(len,broad.values())),
        "distinct_heads":len(broad),"repeated_heads":{k:v for k,v in broad.items() if len(v)>1}}


if __name__=="__main__":
    print(json.dumps(opportunity(),indent=2))
