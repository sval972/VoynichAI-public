"""Pure computations for independent review. Entry point exercises invented rows only."""
from collections import Counter
from hashlib import sha256
import json
import re

LOW = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNPQRSTUVWXYZ123456789!#$%^&*(\\|+")
HIGH = set(range(149, 256)) - {152, 157, 159, 160, 205}
CLOCK = re.compile(r"!((?:0?[1-9])|1[0-2]):([0-5][0-9])")


def membership(db, pages, expected):
    """Opaque IT/ZL strings stay inside SQLite. Output contains only panel/locus keys."""
    db.create_function("allowed_note", 1, lambda x: isinstance(x,str) and bool(CLOCK.fullmatch(x)))
    sql = """WITH plain AS (
      SELECT source_id,locus_id,
        json_extract(record_json,'$.strict_tokens[0]') AS token,
        json_extract(record_json,'$.text_without_comments') AS whole
      FROM loci WHERE page=? AND folio_group=? AND split='train' AND locus_type='Lz'
        AND source_id IN ('IT','ZL') AND alphabet IN ('Eva-','EvaT')
        AND json_extract(record_json,'$.invalid_locus')=0
        AND json_extract(record_json,'$.locator') IN ('@','+','*','=','&','~','/')
        AND json_array_length(record_json,'$.flags')=0
        AND json_array_length(record_json,'$.strict_tokens')=1
        AND NOT EXISTS (SELECT 1 FROM json_each(record_json,'$.boundaries') WHERE value!='certain')
        AND NOT EXISTS (SELECT 1 FROM json_each(record_json,'$.inline_annotations') WHERE NOT allowed_note(value)))
      SELECT i.locus_id FROM plain i JOIN plain z USING(locus_id)
      WHERE i.source_id='IT' AND z.source_id='ZL' AND i.token=z.token AND i.whole IS z.whole
      ORDER BY i.locus_id"""
    keys = [[p,l] for p,g in pages for (l,) in db.execute(sql,(p,g))]
    digest = sha256(json.dumps(keys,separators=(",",":")).encode()).hexdigest()
    if digest != expected or len(set(map(tuple,keys))) != len(keys):
        raise ValueError("cohort mismatch")
    return keys


def address_status(db, page, group, loc, source_pin):
    # No JSON word, count, length, clock, or symbol reaches this addressing step.
    rows = list(db.execute("""SELECT locus_type,alphabet,json_extract(record_json,'$.source_sha256'),
      json_extract(record_json,'$.source_line_start'),json_extract(record_json,'$.source_line_end'),
      json_extract(record_json,'$.invalid_locus'),json_extract(record_json,'$.locator')
      FROM loci WHERE source_id='GC' AND split='train' AND page=? AND folio_group=? AND locus_id=?""",
      (page,group,loc)))
    if not rows:
        return "missing"
    if len(rows) != 1:
        return "duplicate"
    kind,alpha,pin,start,end,invalid,locator = rows[0]
    if pin != source_pin:
        raise ValueError("wrong GC edition")
    if kind!="Lz" or alpha!="v101" or invalid!=0 or locator not in ("@","+","*","=","&","~","/"):
        return "unlocated"
    if type(start) is not int or type(end) is not int or start<1 or end<start:
        return "unlocated"
    return "addressed"


def direct(text, annotations=()):
    if any(not isinstance(s,str) or not CLOCK.fullmatch(s) for s in annotations):
        return "annotation", ()
    if not text:
        return "empty", ()
    if any(c in text for c in ".,"):
        return "boundary", ()
    if any(c in text for c in "?[]{}"):
        return "uncertain", ()
    units = []
    i = 0
    while i < len(text):
        if text[i] in LOW:
            units.append(ord(text[i]))
            i += 1
        else:
            match = re.match(r"@([0-9]{3});", text[i:])
            if match is None or int(match[1]) not in HIGH:
                return "unsupported", ()
            units.append(int(match[1]))
            i += 5
    return "clear", tuple(sorted(Counter(units).values(), reverse=True))


def bounds(panels):
    lengths, profiles = Counter(), Counter()
    missing = 0
    largest = max(map(len,panels))
    for p in panels:
        clear = [s for s in p if s]
        missing += len(p)-len(clear)
        lengths |= Counter(map(sum,clear))
        profiles |= Counter(clear)
    assert lengths.total() <= profiles.total()
    return {name:(max(largest,c.total()),c.total()+missing)
            for name,c in (("length",lengths),("profile",profiles))}


def audit_histograms(sizes, summaries):
    if len(sizes) != len(summaries) or not sizes:
        raise ValueError("missing panel")
    out = {}
    for size,(length,profile,missing) in zip(sizes,summaries,strict=True):
        if type(missing) is not int or missing < 0 or any(type(c) is not int or c<1 for c in profile.values()):
            raise ValueError("invalid count")
        projected = Counter()
        for pattern, count in profile.items():
            if not pattern or tuple(sorted(pattern,reverse=True))!=pattern or any(type(n) is not int or n<1 for n in pattern):
                raise ValueError("invalid profile")
            projected[sum(pattern)] += count
        if any(type(k) is not int or type(c) is not int or k<1 or c<1 for k,c in length.items()):
            raise ValueError("invalid length")
        if projected != length or missing + sum(length.values()) != size:
            raise ValueError("inconsistent panel")
    missed = sum(row[2] for row in summaries)
    for column,name in enumerate(("length","profile")):
        keys = {k for row in summaries for k in row[column]}
        required = sum(max(row[column].get(k,0) for row in summaries) for k in keys)
        out[name] = (max(max(sizes),required),required+missed)
    return out


def address_stage(db, pages, expected):
    """Emit local custody manifest only. Caller binds read-only DB, pins and grant."""
    line_spans = []
    for page,group in pages:
        rows = db.execute("""SELECT source_id,locus_id,json_extract(record_json,'$.source_sha256'),
            json_extract(record_json,'$.source_line_start'),json_extract(record_json,'$.source_line_end')
            FROM loci WHERE page=? AND folio_group=? AND split='train' AND locus_type='Lz'
            AND source_id IN ('IT','ZL')""",(page,group))
        for w,loc,pin,start,end in rows:
            if pin!=expected["sources"][w] or not loc.startswith(page+".") or not (type(start) is type(end) is int and 1<=start<=end):
                raise ValueError("invalid frozen source span")
            line_spans.append([w,page,loc,start,end])
    raw = json.dumps(sorted(line_spans),separators=(",",":")).encode()
    if sha256(raw).hexdigest()!=expected["source_rows"]:
        raise ValueError("source-address commitment mismatch")
    keys = membership(db,pages,expected["membership"])
    census = Counter(p for p,_ in keys)
    if [census[p] for p,_ in pages]!=expected["sizes"] or len(keys)!=expected["eligible"]:
        raise ValueError("allocation mismatch")
    return [[p,loc,address_status(db,p,dict(pages)[p],loc,expected["gc"])] for p,loc in keys]


def aggregate_stage(db, manifest, pages):
    """Only per-panel integer histograms and disjoint missing counts escape."""
    records = []
    for page,group in pages:
        clear, missing = [], Counter()
        for p,loc,status in manifest:
            if p!=page:
                continue
            if status=="addressed":
                row, = db.execute("""SELECT json_extract(record_json,'$.text_without_comments'),
                    json_extract(record_json,'$.inline_annotations') FROM loci
                    WHERE page=? AND folio_group=? AND split='train' AND locus_id=? AND source_id='GC' AND locus_type='Lz'""",
                    (page,group,loc))
                status,pattern = direct(row[0], json.loads(row[1]))
                if status=="clear":
                    clear.append(pattern)
                    continue
            missing[status]+=1
        records.append(dict(size=len(clear)+missing.total(), missing=dict(missing),
            lengths=sorted(Counter(map(sum,clear)).items()),profiles=sorted(Counter(clear).items())))
    return sorted(records,key=lambda r:r["size"])


def disk_audit(records,expected_sizes):
    if [r["size"] for r in records]!=sorted(expected_sizes):
        raise ValueError("incomplete panels")
    summaries = []
    reasons = {"missing","duplicate","unlocated","annotation","empty","boundary","uncertain","unsupported"}
    for r in records:
        l,p = dict(r["lengths"]), {tuple(k):v for k,v in r["profiles"]}
        if len(l)!=len(r["lengths"]) or len(p)!=len(r["profiles"]):
            raise ValueError("duplicate histogram cells")
        if set(r["missing"])-reasons or any(type(v) is not int or v<1 for v in r["missing"].values()):
            raise ValueError("invalid missingness")
        summaries.append((l,p,sum(r["missing"].values())))
    return audit_histograms(sorted(expected_sizes),summaries)


def fixture():
    import sqlite3
    keys = [["p","p.1"]]
    pin = sha256(json.dumps(keys,separators=(",",":")).encode()).hexdigest()
    with sqlite3.connect(":memory:") as db:
        db.execute("CREATE TABLE loci(source_id,page,folio_group,split,locus_type,locus_id,alphabet,record_json)")
        base = dict(strict_tokens=["invented"],text_without_comments="invented",invalid_locus=0,
                    locator="@",flags=[],boundaries=[],inline_annotations=[],source_sha256="pinned",
                    source_line_start=10,source_line_end=10)
        for w,a in (("IT","EvaT"),("ZL","Eva-"),("GC","v101")):
            db.execute("INSERT INTO loci VALUES (?,'p','g','train','Lz','p.1',?,?)",(w,a,json.dumps(base)))
        for val in ("x","@149;@149;","a,a","a.a","[a:b]","???",""):
            db.execute("UPDATE loci SET record_json=? WHERE source_id='GC'",
                       (json.dumps({**base,"text_without_comments":val,"strict_tokens":None}),))
            assert membership(db,[("p","g")],pin)==keys
            assert address_status(db,"p","g","p.1","pinned")=="addressed"
        assert address_status(db,"p","g","p.2","pinned")=="missing"
        spans=[[w,"p","p.1",10,10] for w in ("IT","ZL")]
        exp=dict(sources={"IT":"pinned","ZL":"pinned"},gc="pinned",eligible=1,sizes=[1],membership=pin,
                 source_rows=sha256(json.dumps(spans,separators=(",",":")).encode()).hexdigest())
        manifest=address_stage(db,[("p","g")],exp)
        for val,status in (("@149;*@149;","clear"),("a,b","boundary")):
            db.execute("UPDATE loci SET record_json=? WHERE source_id='GC'",(json.dumps({**base,"text_without_comments":val}),))
            rs=json.loads(json.dumps(aggregate_stage(db,manifest,[("p","g")])))
            assert rs[0]["missing"]==({} if status=="clear" else {status:1})
            assert disk_audit(rs,[1])=={"length":(1,1),"profile":(1,1)}
        db.execute("INSERT INTO loci SELECT * FROM loci WHERE source_id='GC'")
        assert address_status(db,"p","g","p.1","pinned")=="duplicate"
    assert direct("@149;*@149;")==("clear",(2,1))
    assert all(direct(s)[0]!="clear" for s in ("@15;","@152;","a.g","a,g","??","{b}","[a:b]","O"))
    assert direct("Nn")[1]==(1,1) and direct("aa")[1]==(2,)
    assert bounds([[(2,)]*16,[(1,1)]*15])=={"length":(16,16),"profile":(31,31)}
    assert bounds([[(2,)]*16,[(2,)]*14+[()]])=={"length":(16,17),"profile":(16,17)}
    assert bounds([[(),()],[()]])=={"length":(2,3),"profile":(2,3)}
    sizes = [8,6,5,18,11,22,13,9]
    panels = [[(2,)]*n for n in sizes]
    assert bounds(panels)=={"length":(22,22),"profile":(22,22)}
    panels[3] = [(1,1,1)]*18
    assert bounds(panels)=={"length":(40,40),"profile":(40,40)}
    panels[3] = [(1,1)]*18
    assert bounds(panels)=={"length":(22,22),"profile":(40,40)}
    panels[3][-1] = ()
    rows = [(Counter(sum(s) for s in p if s),Counter(s for s in p if s),p.count(())) for p in panels]
    assert bounds(panels)==audit_histograms(sizes,rows)
    rows[3][0][3] = 1
    try:
        audit_histograms(sizes,rows)
    except ValueError:
        pass
    else:
        raise AssertionError("corrupt projection admitted")
    print("Invented address invariance, membership, faults, direct units and nested bounds passed")


if __name__=="__main__":
    fixture()
