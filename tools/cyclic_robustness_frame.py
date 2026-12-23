"""Use only after the dedicated release. No data are read at import."""
from collections import defaultdict
import json
from hashlib import sha256

from tools.cyclic_robustness import raw


MODES=("raw","compound")
WITNESSES=("IT","ZL")
MASS={"raw":25095,"compound":22438}
# Aggregate commitments in the four released E2398 primary outputs. Same by design.
WORD_DIGEST={"raw":"6537f6902f62b46a14ac2b692a07e0e51d5ae6f948965be60fd5d6e932fed557",
             "compound":"13d455cd4c4db69059a5549d01015972f17675a912a85280c680cf7270b92a53"}
EXPAND={"K":"ckh","T":"cth","P":"cph","F":"cfh","C":"ch","S":"sh"}


def build(visit,expected=None):
    segments={(w,m):defaultdict(list) for w in WITNESSES for m in MODES}
    sheets={}
    def collect(panel,span,sheet,word):
        kind,w,m=panel
        if kind=="joint":
            if span in sheets and sheets[span]!=sheet:
                raise ValueError("physical sheet fork within a stretch")
            sheets[span]=sheet
            segments[w,m][span].append(word)
    visit(collect)
    for m in MODES:
        if list(segments["IT",m].items())!=list(segments["ZL",m].items()):
            raise ValueError("primary witnesses differ in address, order, spelling or segmentation")
    result={}
    raw_panel=segments["IT","raw"]
    for m in MODES:
        panel=segments["IT",m]
        if list(panel)!=list(raw_panel):
            raise ValueError("literal and compound physical segments differ")
        binding=sha256(json.dumps(list(panel.items()),separators=(",",":")).encode()).hexdigest()
        locators=[]
        rows=[]
        for span,words in panel.items():
            locus,start,end=span
            if end-start!=len(words) or len(raw_panel[span])!=len(words):
                raise ValueError("incorrect coverage at source ranks")
            line=[]
            for i,(word,literal) in enumerate(zip(words,raw_panel[span],strict=True)):
                offset=0
                for c in word:
                    original=EXPAND.get(c,c) if m=="compound" else c
                    if not literal.startswith(original,offset):
                        raise ValueError("original spellings differ after expansion")
                    line.append((locus,start+i+1,offset,offset+len(original)))
                    offset+=len(original)
                if offset!=len(literal):
                    raise ValueError("replacement clipped a sign")
            rows.append("".join(words))
            locators.append(line)
        d=dict(spans=len(rows),lines=len({key[0] for key in panel}),sheets=len(set(sheets.values())),
               words=sum(map(len,panel.values())),n=sum(map(len,rows)),segments_digest=binding)
        if expected is not None and d!=expected[m]:
            raise ValueError("stage differs from prior published physical frame")
        # The auditor constructs literal word offsets directly and greedily tokenizes via
        # startswith in descending pattern length. It never uses the producer's output units.
        independently=[]
        other_rows=[]
        table=sorted(((s,c) for c,s in EXPAND.items()),key=lambda x:-len(x[0])) if m=="compound" else []
        for (locus,start,_),words in segments["ZL","raw"].items():
            loc=[]
            sequence=[]
            for rank,word in enumerate(words,start+1):
                j=0
                while j<len(word):
                    frag,label=next(((f,z) for f,z in table if word.startswith(f,j)),(word[j],word[j]))
                    loc.append((locus,rank,j,j+len(frag)))
                    sequence.append(label)
                    j+=len(frag)
            independently.append(loc)
            other_rows.append("".join(sequence))
        if independently!=locators or other_rows!=rows:
            raise ValueError("independent literal-position reconstruction differs")
        result[m]=dict(stretches=rows,offsets=locators,frame=d,offset_sha256=sha256(raw(locators)).hexdigest())
    return result


def native():
    expected={m:dict(spans=737,lines=637,sheets=25,words=4718,n=MASS[m],
                     segments_digest=WORD_DIGEST[m]) for m in MODES}
    return build(visit_joint,expected)


def visit_joint(emit):
    """E2398 admission/addresses; deliberately tokenize only jointly eligible ranges."""
    from tools.cyclic_robustness_release import authenticated
    from tools.cyclic_capacity_frame import OLD,LINES,PINS,clean,certain_ranges
    from tools.three_stock_frame import frame,pages,connection
    from tools.three_stock_bounds import units
    authenticated()
    for p,h in PINS.items():
        if sha256(p.read_bytes()).hexdigest()!=h:
            raise ValueError("inherited frame file changed")
    if json.loads(json.dumps(frame()))!=json.loads(OLD.read_bytes()):
        raise ValueError("E2389 input manifest changed")
    allow={page:(q,s,leaf,split) for q,s,leaf,page,split in pages()}
    records=json.loads(LINES.read_bytes())["lines"]
    selected=sorted((key,t) for key,t in records.items() if t["reason"]=="original enrollment")
    if len(selected)!=640:
        raise ValueError("unexpected original roster")
    with connection() as db:
        for key,meta in selected:
            page,locus=key.split("/")
            q,s,leaf,split=allow[page]
            found=db.execute("SELECT source_id,record_json FROM loci WHERE page=? AND folio_group=? "
                             "AND split=? AND locus_id=? AND source_id IN ('IT','ZL') "
                             "AND locus_type IN ('P0','P1')",(page,leaf,split,locus)).fetchall()
            pair={w:json.loads(value) for w,value in found}
            if len(found)!=2 or set(pair)!=set(WITNESSES):
                raise ValueError("missing or repeated witness")
            if not all(clean(row) for row in pair.values()):
                continue
            a,b=(pair[w]["strict_tokens"] for w in WITNESSES)
            if [i for i,(x,y) in enumerate(zip(a,b,strict=True),1) if x==y]!=meta["agreed_ranks_one_based"]:
                raise ValueError("prior agreement roster mismatch")
            for start,end in certain_ranges(a,b):
                for w in WITNESSES:
                    for mode in MODES:
                        for word in pair[w]["strict_tokens"][start:end]:
                            emit(("joint",w,mode),(key,start,end),(q,s),units(word,mode=="compound"))
