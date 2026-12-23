"""Known-text manuscript generators and witness-specific observation masks."""
from collections import defaultdict, deque
from functools import lru_cache
import hashlib
import json
import random
import re

from src.statistics.campaign_generators import ROOT, Naibbe, check, known_lines, normalized_words, script_line, timm_lines
from src.statistics.campaign_rivals import CoordinateCode, Grille

DESIGN = ROOT/"results/E2359/calibration_design"
WORKS = ("nathist_book16.txt","pg227.txt","divina_commedia.txt","pg45334.txt")


def records(name):
    return [json.loads(row) for row in (DESIGN/name).read_bytes().splitlines()]


def seed_for(*values):
    material=json.dumps(values,separators=(",",":")).encode()
    return int.from_bytes(hashlib.sha256(material).digest()[:8],"big")


@lru_cache(maxsize=4)
def plaintext(name):
    if name not in WORKS:
        raise ValueError("Unknown work")
    if name.startswith("pg"):
        manifest=json.loads((ROOT/"results/E2359/admission/independent_works.json").read_bytes())
        path=ROOT/"data/raw/campaign_known_inputs"/name
        check(path,next(r["sha256"] for r in manifest if r["file"]==name))
        raw=path.read_text(encoding="utf-8-sig").splitlines()
        first,last=(47,10409) if name=="pg227.txt" else (2182,25364)
        body="\n".join(raw[first-1:last])
        body=re.sub(r"\[Illustrazione:[^\]]*\]"," ",body,flags=re.I)
        lines=[line for line in body.splitlines() if not re.fullmatch(
            r"\s*(?:AENEIDOS|(?:LIBER|CAPITOLO)\s+[MDCLXVI]+\.?)\s*",line,re.I)]
    else:
        lines=[line for _,line in known_lines(name)]
    return tuple(w for line in lines for w in normalized_words(line.replace("æ","ae").replace("Æ","AE")))


def source_block(name,partition):
    words=plaintext(name)
    # Independent contiguous source thirds. Replicates may reuse passages within a third.
    pos={"reference":0,"band":1,"challenge":2}[partition]
    return words[len(words)*pos//3:len(words)*(pos+1)//3]


def ordered_pages():
    def order(row):
        parts=re.fullmatch(r"f(\d+)([rv])(\d*)",row["page"])
        return int(parts[1]),parts[2],int(parts[3] or 0)
    return sorted(records("prose_pages.jsonl"),key=order)


def generate(family,seed,partition,run_directory=None):
    pages=ordered_pages()
    if family=="timm":
        locations=[]
        flags=[]
        for page in pages:
            for i in range(1,page["maximum"]+1):
                last=i==page["maximum"]
                locations.append((page["page"],i))
                flags.append(str(int(i==1 or i in page["starts"]) +
                                 2*int(last or i in page["ends"])+4*int(last)))
        if run_directory is None:
            raise ValueError("Isolated run directory required")
        timm_seed=1+(seed%9999)
        words=timm_lines(run_directory,timm_seed,len(locations)+1,roles="".join(flags))
        return dict(zip(locations,words,strict=True)),[dict(java_seed=timm_seed,roles="".join(flags))]
    encoder=Naibbe(seed) if family=="naibbe" else None
    code=CoordinateCode(seed_for("codebook",0) if family=="shuffled_code" else None)
    rng=random.Random(seed_for(seed,"generation"))
    grille=Grille(seed) if family=="grille" else None
    output={}
    provenance=[]
    for page in pages:
        p=page["page"]
        draw=random.Random(seed_for(seed,"source",p))
        work=draw.choice(WORKS)
        stock=source_block(work,partition) if not grille else ()
        index=draw.randrange(len(stock)) if stock else 0
        initial=index
        buffer=deque()
        if grille:
            grille.new_page()
        for ordinal in range(1,page["maximum"]+1):
            # Common full-line capacity. Paragraph-final shortening is supplied to every entry.
            width=max(15,draw.randrange(55)) if ordinal in page["ends"] or ordinal==page["maximum"] else 55
            if grille:
                words=grille.line(width)
            else:
                words=[]
                n=0
                while n<width:
                    if encoder:
                        if not buffer:
                            inputs=[]
                            chars=0
                            while chars<55:
                                w=stock[index%len(stock)]
                                index+=1
                                inputs.append(w)
                                chars+=len(w)+int(len(inputs)>1)
                            buffer.extend(encoder.line(" ".join(inputs)))
                        token=buffer.popleft()
                    else:
                        w=stock[index%len(stock)]
                        index+=1
                        if family in ("coordinate","shuffled_code"):
                            token,=code.line(w)
                        else:
                            token,=script_line(w,family,rng)
                    words.append(token)
                    n+=len(token)+int(len(words)>1)
            if not words or any(not w for w in words):
                raise ValueError("Empty generated line")
            output[p,ordinal]=words
        provenance.append(dict(page=p,work=None if grille else work,offset=initial,
                               normalized_words_consumed=index-initial,unused_terminal_codewords=len(buffer)))
    return output,provenance


def observation(book,witness):
    if witness not in ("ZL","IT"):
        raise ValueError(witness)
    layout=[r for r in records("layout.jsonl") if r["witness"]==witness]
    coords=[r for r in records("opening_coordinates.jsonl") if r["witness"]==witness]
    folds=defaultdict(list)
    classes=defaultdict(set)
    for r in layout:
        if r["currier"]:
            classes[r["physical_group"]].add(r["currier"])
    for g in sorted({r["physical_group"] for r in layout+coords}):
        if len(classes[g])>1:
            raise ValueError("Mixed class at group level")
        folds[tuple(classes[g])].append(g)
    assignments={g:i%2 for gs in folds.values()
                 for i,g in enumerate(sorted(gs,key=lambda x:seed_for("fold",x)))}
    rows=[]
    for r in layout:
        words=book[r["page"],r["ordinal"]]
        if len(words)<3:
            continue
        g=r["physical_group"]
        rows.append(dict(group=g,page=r["page"],ordinal=r["ordinal"],words=words,fold=assignments[g],
                         section=r["section"],hand=r["hand_code"],start=r["paragraph_start"],
                         end=r["paragraph_end"],**{"class":r["currier"]}))
    openings=[]
    for r in coords:
        # The witness contributes a clear-window mask. Apply the length filter to the
        # generated opening, independent of the length of the original first word.
        words=tuple(book[r["page"],r["anchor"]+i][0] for i in (1,2,3))
        if len(words[0])>1:
            g=r["physical_group"]
            openings.append(dict(group=g,fold=assignments[g],words=words))
    return rows,openings
