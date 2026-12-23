"""First Study Group native TRAIN projection and per-reading dictionary certificates."""
from collections import Counter,defaultdict
from hashlib import sha256
from pathlib import Path
import json,re,sqlite3
from src.corpus import ivtff
from src.statistics import canonical_families as family, occurrence_ambiguity as occ

SOURCE_SHA="a1460a05ff610a406e62b4095a8f8e88c04653c1ef4aa5ad6428ddb1ac01fe06"
WITNESSES=("ZL_EVA","IT_EVA","FG_FSG")
META="source_id,locus_id,transcriber,page,folio_group,split,alphabet,locus_type"


def normalize(raw,audit):
    # A conservative literal string subset of the named native notation.
    if audit:
        chunks=[];i=0
        while i<len(raw):
            c=raw[i]
            if c=="<":
                end=raw.find(">",i+1)
                if end<0:return None
                tag=raw[i+1:end]
                if tag.startswith("!"):
                    if re.search("truncat|cut off|incomplete",tag,re.I):return None
                elif tag not in ("%","$") and not re.fullmatch("@[A-Z]=.",tag):return None
                i=end+1
            elif c.isspace():i+=1
            else:chunks.append(c);i+=1
        s="".join(chunks)
        parts=s.split(".")
        if not all(w and w.isascii() and w.isalnum() for w in parts):return None
        return parts
    try:view=ivtff.text_view(raw)
    except ValueError:return None
    if set(view["flags"])-{"uppercase","not_plain_lowercase_eva"}:return None
    s=view["text_without_comments"]
    return s.split(".") if re.fullmatch(r"[A-Za-z0-9]+(?:\.[A-Za-z0-9]+)*",s) else None


def decode(row,meta,audit):
    source,locus,tr,page,g,role,alpha,kind=meta
    assert (row["source_id"],row["locus_id"],row["transcriber"] or "",row["page"],row["folio_group"],row["split"],row["alphabet"],row["locus_type"])==meta
    assert (source,role,alpha,row["source_sha256"])==("FG","train","FSG-",SOURCE_SHA)
    blocks=list(ivtff.logical_lines(row["raw_source_lines"]))
    assert len(blocks)==1
    start,end,_,line=blocks[0];m=ivtff.LOCUS.fullmatch(line)
    assert m and end-start==row["source_line_end"]-row["source_line_start"]
    assert (m["page"],m["number"],m["transcriber"] or "",m["kind"],m["locator"],m["text"].strip())==(page,locus.rsplit(".",1)[1],tr,kind,row["locator"],row["raw_text"])
    if row["invalid_locus"] or row["locator"]=="!":return "INVALID_LOCUS",None
    if "linked_fragment" in row["line_analysis_exclusions"]:return "LINKED_FRAGMENT",None
    ws=normalize(row["raw_text"],audit)
    if ws is None:return "NONREGULAR_OR_UNCERTAIN",None
    if not 3<=len(ws)<=64:return "OUTSIDE_3_TO_64",None
    return "ACCEPT",ws[1:]


def project_database(db,split,audit,checkpoint):
    # No unscoped full-table SELECT, raw file read or non-TRAIN fallback.
    db.execute("PRAGMA query_only=ON");db.execute("PRAGMA temp_store=MEMORY")
    result={};ledger=[];seen=set()
    for g,layout in sorted(split.items()):
        if layout["split"]!="train":continue
        pages=sorted(set(layout["pages"]));assert pages
        marks=",".join("?" for _ in pages)
        scope=f"source_id=? AND split=? AND folio_group=? AND page IN ({marks})"
        params=("FG","train",g,*pages)
        metas=list(db.execute("SELECT "+META+" FROM loci WHERE "+scope+" ORDER BY locus_id,transcriber",params))
        ids=Counter(m[1] for m in metas)
        for meta in metas:
            source,locus,tr,page,group,role,alpha,kind=meta
            assert source=="FG" and role=="train" and group==g and page in pages and alpha=="FSG-"
            assert locus.startswith(page+".") and (locus,tr) not in seen
            seen.add((locus,tr));entry=dict(key=[page,locus],group=g,transcriber=tr,kind=kind)
            if ids[locus]!=1:reason="MULTIPLE_RECORDED_READINGS"
            elif kind not in ("P0","P1"):reason="NON_PROSE_KIND"
            else:
                query="SELECT record_json FROM loci WHERE "+scope+" AND locus_id=? AND transcriber=? AND alphabet='FSG-' AND locus_type=?"
                payload,=db.execute(query,(*params,locus,tr,kind)).fetchone()
                row=json.loads(payload);entry["record_json_sha256"]=sha256(payload.encode()).hexdigest()
                entry["raw_source_lines"]=row["raw_source_lines"]
                entry["raw_lines_sha256"]=sha256(row["raw_source_lines"].encode()).hexdigest()
                entry["source_lines"]=[row["source_line_start"],row["source_line_end"]]
                entry["flags"]=row["flags"];entry["source_exclusions"]=row["line_analysis_exclusions"]
                reason,words=decode(row,meta,audit)
                if words is not None:
                    entry["words"]=words;result[page,locus]=(g,words)
            entry["disposition"]=reason;ledger.append(entry)
        checkpoint("metadata_and_train",g,len(metas))
    return result,ledger


def assess(rows,audit,checkpoint,breadth=True):
    """Never combine alphabets. Zero-edge physical groups are explicit."""
    books=defaultdict(Counter)
    for key,g,graph in rows:books[g].update(graph)
    grouped={g:[[a,b,n] for (a,b),n in sorted(c.items())] for g,c in books.items()}
    evaluated=family.evaluate(grouped,audit,checkpoint=lambda g,c:checkpoint("dictionary",g,c["lower"],c["upper"],c["total"]))
    breadth_result=None
    if breadth and evaluated["status"]!="INSUFFICIENT_SUPPORT":
        breadth_result=occ.panel([(key,c) for key,g,c in rows],audit,lambda *args:checkpoint("breadth",*args))
    return dict(records=len(rows),groups=len(books),edge_groups=sum(bool(c) for c in books.values()),dictionary=evaluated,breadth=breadth_result)


def analyze(fg,records,paired,audit,checkpoint):
    roster={tuple(r["key"]):row for r,row in zip(records,paired,strict=True)}
    overlap=sorted(set(roster)&set(fg))
    native={}
    for key,(g,ws) in sorted(fg.items()):
        entries=family.counts([dict(text=" ".join(ws),group=g)],audit)[g]
        native[key]=Counter({(a,b):n for a,b,n in entries})
    allfg=assess([(k,fg[k][0],native[k]) for k in sorted(fg)],audit,checkpoint,False)
    selected={}
    for i,v in enumerate(WITNESSES):
        rows=[]
        for k in overlap:
            g=roster[k][0];assert fg[k][0]==g
            rows.append((k,g,native[k] if v=="FG_FSG" else roster[k][i+1]))
        selected[v]=assess(rows,audit,checkpoint)
    tags=[r["dictionary"]["status"] for r in selected.values()]
    if "INSUFFICIENT_SUPPORT" in tags:decision="MATCHED_SUPPORT_INSUFFICIENT"
    elif all(t=="NINETY_PERCENT_EXCLUDED" for t in tags):decision="THREE_READING_EXCLUSION"
    elif tags==["NINETY_PERCENT_EXCLUDED"]*2+["NINETY_PERCENT_CONSTRUCTIBLE"]:decision="FSG_MATCHED_CONTRAST"
    elif all(t=="NINETY_PERCENT_CONSTRUCTIBLE" for t in tags):decision="THREE_READING_CONSTRUCTIBLE"
    else:decision="OPEN_OR_MIXED"
    return dict(outcome=decision,all_fg=allfg,matched=selected,overlap=overlap,
                eva_only=sorted(set(roster)-set(fg)),fg_only=sorted(set(fg)-set(roster)),
                fg_edges=[[k,fg[k][0],[[a,b,n] for (a,b),n in sorted(c.items())]] for k,c in sorted(native.items())])
