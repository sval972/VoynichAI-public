"""Read first-hand, plain word forms from single-leaf, independently numbered verses."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import re
import unicodedata
import xml.etree.ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT/"literature/raw/concordance_20261126/IGNTP_greek_john_transcriptions.zip"
ARCHIVE_SHA = "203580a25f3f4afb1676712a7744a781c609c71967a1b208c9be56e81c1c7449"
BOOKS = {"03":"donor","01":"calibration","05":"target"}


def tag(e):
    return e.tag.rsplit("}",1)[-1]


def manuscript(book, *, reveal=False, reference_sites=None):
    if book not in BOOKS or (book=="05" and reveal):
        raise ValueError("Role not permitted")
    if reference_sites is not None and (book!="05" or not (ROOT/"results/E2364/attempt.json").is_file()):
        raise ValueError("Target references require a released attempt")
    if sha256(ARCHIVE.read_bytes()).hexdigest()!=ARCHIVE_SHA:
        raise ValueError("Changed edition")
    with ZipFile(ARCHIVE) as z:
        xml = z.read("04_"+book+".xml")
    root = ET.fromstring(xml)
    body, = (x for x in root.iter() if tag(x)=="body")
    page = None
    verse = None
    seen = Counter()
    locations = defaultdict(set)
    words = defaultdict(list)
    opaque = {}
    invalid = set()

    def visit(el):
        nonlocal verse,page
        t = tag(el)
        if t=="rdg" and el.get("type")!="orig":
            return
        if t in {"note","fw"}:
            return
        if t=="pb":
            match = re.fullmatch(r"(\d+)([rv]?)",el.get("n",""))
            page = None if not match else int(match[1])
            if match and not match[2]:
                page = (page+1)//2  # numbered pages rather than recto/verso labels
            if verse:
                locations[verse].add(page)
            return
        if t=="ab":
            if verse is not None:
                raise ValueError("Nested verse")
            v = re.fullmatch(r"B04K(\d+)V(\d+)",el.get("n",""))
            if v:
                verse = (int(v[1]),int(v[2]))
                seen[verse]+=1
        if t=="gap" and verse:
            invalid.add(verse)
        if t=="w" and verse:
            locations[verse].add(page)
            # Word position is not used. Omit decorated, uncertain, supplied or divided forms.
            if all(tag(n) in {"w","lb"} for n in el.iter()):
                value = unicodedata.normalize("NFC","".join("".join(el.itertext()).split()).casefold())
                if value and all(unicodedata.name(c,"").startswith("GREEK ") and c.isalpha() for c in value):
                    symbol = opaque.setdefault(value,len(opaque)+1)
                    if reference_sites is not None:
                        key = (verse,len(words[verse]))
                        if key in reference_sites:
                            reference_sites[key] = sha256(value.encode()).hexdigest()
                    words[verse].append(value if reveal else symbol)
        for child in el:
            visit(child)
        if t=="ab":
            verse = None
    visit(body)
    return {v:(next(iter(locations[v])),w) for v,w in words.items() if seen[v]==1 and
            v not in invalid and len(locations[v])==1 and None not in locations[v] and len(w)>=4}


def panel(book):
    donor = manuscript("03",reveal=True)
    target = manuscript(book)
    strata = defaultdict(list)
    hold = defaultdict(set)
    for v,(leaf,words) in target.items():
        if leaf%4==0 and v in donor:
            strata[leaf].append(v)
        elif leaf%4==2:
            for w in words:
                hold[w].add(leaf)
    pairs = []
    for g,vs in sorted(strata.items()):
        order = sorted(vs,key=lambda v:(len(donor[v][1]),v))
        pairs.extend((g,a,b) for a,b in zip(order[::2],order[1::2]))
    return donor,target,pairs,hold


def inventory(book):
    donor,target,pairs,hold = panel(book)
    sites = defaultdict(set)
    leaves = defaultdict(set)
    freq = Counter()
    for g,a,b in pairs:
        for v in (a,b):
            freq.update(target[v][1])
            for w in target[v][1]:
                sites[w].add(v)
                leaves[w].add(g)
    common = {w for w,n in sorted(freq.items(),key=lambda item:(-item[1],item[0]))[:20]}
    ids = [w for w in sites if len(sites[w])>=3 and len(leaves[w])>=2 and len(hold[w])>=2 and w not in common]
    return {"shared_single_leaf_verses":len(set(donor)&set(target)),"fitting_verses":2*len(pairs),
            "fitting_leaves":len({g for g,_,_ in pairs}),"eligible_types":len(ids),
            "held_leaves":len({g for w in ids for g in hold[w]})}


if __name__=="__main__":
    for book in ["01","05"]:
        print(BOOKS[book],inventory(book))
