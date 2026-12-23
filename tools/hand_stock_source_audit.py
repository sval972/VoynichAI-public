"""Independent E2393 attribution audit. Exports numerical metadata and local row hashes."""
import hashlib
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path


ARTICLE = Path("literature/raw/LR027/text_pages_v1.json")
FRAME = Path("results/E2393/hand_frame.json")
SOURCE = Path("results/E2392/frame.json")
COLLATION = Path("results/E2389/frame.json")
INDEX = Path("tmp/allen_20261130/index.json")
OUT = Path("results/E2393/hand_source_audit.json")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def check(ok, message):
    if not ok:
        raise ValueError(message)


def numbers(span):
    fields = list(map(int,re.split("[-–]",span)))
    return set(range(fields[0],fields[-1]+1))


def folio(side):
    return int(re.fullmatch(r"f(\d+)[rv]\d*",side)[1])


def printed_rows(pages):
    result = []
    quire = None
    sections = ("Botanical","[unknown]","Balneology","Rose","Recipes")
    # Work only within the two table bodies. Numeric-only continuations of a
    # multi-line section name must include the explicit quire, folio and scribe.
    for page in (18,19):
        body = pages[page].split("(for mixed quires)\n",1)[1]
        lines = body.replace("\nlacking)"," lacking)").splitlines()
        for line in lines:
            text = " ".join(line.split())
            if text in {"Zodiac/","Astronomy","Botanical/","Recipes","Starred","paragraphs"}:
                continue
            fields,_,tail = text.partition(" (")
            cells = fields.split()
            named = cells[0] in sections
            if named:
                cells = cells[1:]
            # The only multi-cell scribe field in print contains a comma.
            if cells[-2].endswith(","):
                cells[-2:] = [cells[-2]+cells[-1]]
            check(len(cells)==3 or (len(cells)==2 and named and quire), "unknown table structure")
            if len(cells)==3:
                quire = int(cells.pop(0))
            span,h = cells
            check(re.fullmatch(r"\d+(?:[-–]\d+)?",span) and
                  re.fullmatch(r"(?:[1-5](?:[/,][1-5])?|lacking)",h),"unrecognized printed cells")
            note = ("("+tail) if tail else ""
            annotations = re.findall(r"\(([^()]*)\)",note)
            check(" ".join("("+s+")" for s in annotations)==note,"unparsed table note")
            missing,side_changes = set(),set()
            for s in annotations:
                gap = re.fullmatch(r"fols?\. (\d+(?:[-–]\d+)?) lacking",s)
                exception = re.fullmatch(r"([1-5]) on (\d+[rv])",s)
                check(gap or exception,"unclassified note")
                if gap:
                    missing.update(numbers(gap[1]))
                else:
                    side_changes.add("f"+exception[2])
            result.append(dict(quire=quire,pdf=page,leaves=numbers(span),label=h,missing=missing,
                               side_changes=side_changes,flags=annotations,hash=sha(line.encode())))
    return result


def run():
    frozen = json.loads(FRAME.read_bytes())
    article = ARTICLE.read_bytes()
    check(sha(article)==frozen["inputs"][str(ARTICLE)],"changed source edition")
    pages = {x["PDF_page"]:x["text"] for x in json.loads(article)}
    rows = printed_rows(pages)
    raw = SOURCE.read_bytes()
    check(sha(raw)==frozen["inputs"][str(SOURCE)],"changed enrolled lines")
    # The individual line records are the first member of compact JSON. Avoid
    # decoding or displaying the pooled spelling inventories in subsequent members.
    head = b'{"lines":'
    boundary = raw.index(b',"totals":')
    check(raw.startswith(head),"unexpected frame order")
    structural = json.loads(raw[len(head):boundary])
    lengths = {k:1+len(v["raw"]["IT"]) for k,v in structural.items() if isinstance(v.get("raw"),dict)}
    check(set(lengths)==set(frozen["hands"]),"structural roster changed")
    physical = {k.split("/")[0] for k in lengths}
    previous = frozen["by_page"]
    check(set(previous)==physical,"page roster changed")
    leaves = {folio(p) for p in physical}
    check(sha(INDEX.read_bytes())==frozen["inputs"][str(INDEX)],"changed metadata concordance")
    allen = {x["page"]:str(x["hand"]) for x in json.loads(INDEX.read_bytes())["pages"] if x["page"] in physical}
    collation = {p:q for q,_,_,p,_ in json.loads(COLLATION.read_bytes())["pages"] if p in physical}
    assignments, matched = {},Counter()
    quire_differences = Counter()
    by_pdf_row = []
    for r in rows:
        hits = {p for p in physical if folio(p) in r["leaves"]}
        bad = set()
        for p in hits:
            check(p not in assignments,"overlapping Table 1 rows")
            exceptional = (folio(p) in r["missing"] or any(p.startswith(v) for v in r["side_changes"])
                           or len(r["label"])!=1 or r["label"]!=allen[p])
            if exceptional:
                bad.add(p)
            assignments[p] = None if exceptional else r["label"]
            if collation[p]!=r["quire"]:
                quire_differences[r["quire"],collation[p]] += 1
        for n in r["flags"]:
            matched["noted_ranges"] += len(hits) if n==r["flags"][0] else 0
        if r["flags"] or hits:
            by_pdf_row.append(dict(pdf_page=r["pdf"],row_sha256=r["hash"],roster_panels=len(hits),
                                   note_count=len(r["flags"]),affected_panels=len(bad)))
    check(set(assignments)==physical,"no unique Table 1 row")
    # Source-side checks refer to the pinned edition's paragraphs as well as its
    # table. Keep the actual out-of-roster identities local to this calculation.
    prose = {p:" ".join(unicodedata.normalize("NFKC",pages[p]).split()) for p in (13,16,17,20)}
    check("preliminary results" in prose[13] and "Currier identi" in prose[16],"missing source qualifications")
    check("making a previously unnoticed appearance" in prose[16],"missing reassignment")
    revised = set.union(*(r["leaves"] for r in rows if r["quire"]==6 and r["label"]=="5"))
    split_face = re.search(r"Scribe 1 wrote folio (\d+v), while Scribe 5 wrote the other three pages.*?\(fols\. (\d+r), (\d+r), and (\d+v)\)",prose[17])
    check(split_face and "somewhat problematic" in prose[17],"unverified recto/verso scope")
    qualified = {"f"+split_face[1]}
    other_faces = {"f"+p for p in split_face.groups()[1:]}
    mixed_foldout = set.union(*(r["leaves"] for r in rows if "," in r["label"]))
    check("apparently (but not definitely)" in prose[17] and "six panels" in prose[17] and
          "nine- segment" in prose[17],"missing foldout qualification")
    recto = re.search(r"exception of folio (\d+r), where the first twelve lines",prose[17])
    check(recto and "first twelve lines before Scribe 3 takes over" in prose[20],"missing restricted hand change")
    base = "f"+recto[1]
    exceptional_faces = set.union(*(r["side_changes"] for r in rows))
    check(exceptional_faces=={base},"unresolved difference between table and prose")
    gaps = set.union(*(r["missing"] | (r["leaves"] if r["label"]=="lacking" else set()) for r in rows))
    exceptions = [
        ("Earlier writer attribution revised for one two-leaf sheet",16,1,len(leaves & revised)),
        ("Verso attribution qualified in the source",17,2,len(physical & qualified)),
        ("Other three faces of that sheet assigned to a different hand",17,2,len(physical & other_faces)),
        ("One foldout with a hand on each face; one of the assignments is tentative",17,3,len(leaves & mixed_foldout)),
        ("First twelve lines on one recto receive another hand; assignment does not extend to verso",17,3,
         sum(p.startswith(base) for p in physical)),
        ("Missing folios in table and notes",19,None,len(gaps & leaves))]
    check(all(n==0 for _,_,_,n in exceptions),"prose/table exception intersects roster; review required")
    line_hand = {k:assignments[k.split("/")[0]] for k in lengths}
    totals = {}
    for h in ("1","2","3","4","5",None):
        ids = [k for k,x in line_hand.items() if x==h]
        panels = {k.split("/")[0] for k in ids}
        totals[str(h)] = dict(pages=len(panels),folios=len({folio(p) for p in panels}),lines=len(ids),
                              occurrences=sum(lengths[k] for k in ids))
    check(totals==frozen["totals"] and line_hand==frozen["hands"],"hand denominator or line assignment changed")
    check(all(v==previous[p]["hand"]==allen[p] for p,v in assignments.items()),"transmission check failed")
    return dict(article_sha256=sha(article),hand_frame_sha256=sha(FRAME.read_bytes()),table_pdf_pages=[18,19],
                printed_pages=[177,178],dated_attributions_preliminary=True,totals=totals,
                enclosed_table_rows=len(rows),table_row_evidence=by_pdf_row,
                enrolled_panels_with_notes_on_their_range=matched["noted_ranges"],
                exceptions=[dict(scope=s,pdf_page=p,paragraph=q,roster_intersections=n) for s,p,q,n in exceptions],
                quire_numbering=[dict(Davis=q,project=r,enrolled_panels=n) for (q,r),n in quire_differences.items()],
                page_assignment_changes=0,occurrence_changes=0,panel_concordance=len(physical),
                manuscript_inputs="Only existing counts, roster locators, published attribution and index metadata used in checks.")


if __name__=="__main__":
    result = run()
    payload = (json.dumps(result,indent=2,sort_keys=True)+"\n").encode()
    if OUT.exists():
        check(OUT.read_bytes()==payload,"previous evidence differs")
    else:
        with OUT.open("xb") as f:
            f.write(payload)
    print(sha(payload))
