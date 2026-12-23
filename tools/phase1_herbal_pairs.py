"""Prepare external description, remedy and wrong-chapter offers in separate custody."""
from collections import Counter,defaultdict
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import re
from tools.gerard_paired_plate_intake import candidates
from tools.phase1_herbal_cards import CROPS,SOURCE

OUT=Path("results/preparation/phase1/herbal_pairs")


def save(name,value):
    raw=(json.dumps(value,sort_keys=True,separators=(",",":"))+"\n").encode()
    path=OUT/name
    if path.exists():assert path.read_bytes()==raw
    else:path.write_bytes(raw)
    return sha256(raw).hexdigest()


def build():
    OUT.mkdir(exist_ok=True)
    original=candidates(include_passages=True)
    old=set(map(int,json.loads(Path("results/E2377/sources.json").read_bytes())))
    seen=old|set(CROPS)
    assert len(original)==len({r["leaf"] for r in original})==len({r["chapter"] for r in original})
    # Suppress every chapter/figure word of this roster in both text roles. This can
    # discard ordinary vocabulary. Other synonyms in running prose are uncertified.
    deny=set()
    for r in original:
        deny.update(re.findall("[a-z]+",(r["chapter"]+" "+r["figure"]).lower()))
    pool=defaultdict(list)
    counts=Counter()
    for r in original:
        counts["entitled_joins"]+=1
        if r["leaf"] in seen:
            counts["prior_exposed"]+=1
            continue
        counts["unexposed_joins"]+=1
        fields=[[v for v in r[key] if v not in deny][:44] for key in ("description_words","remedy_words")]
        if min(map(len,fields))<44:
            counts["insufficient_after_title_filter"]+=1
            continue
        pool[r["book"]].append((r,fields))
    symbols=sorted({w for rows in pool.values() for _,fields in rows for field in fields for w in field})
    rng=Random(501253)
    handles=rng.sample(range(10000000,99999999),len(symbols))
    encoding=dict(zip(symbols,handles))
    fields={}
    key=[]
    scans=Counter()
    for book,rows in sorted(pool.items()):
        # Adjacent chapters in a fixed address hash order provide disjoint wrong pairs.
        rows.sort(key=lambda x:sha256(f"phase1-object-field/{book}/{x[0]['leaf']}".encode()).digest())
        for x,y in zip(rows[::2],rows[1::2]):
            entry=[]
            for r,texts in (x,y):
                ids=[]
                for content in texts:
                    ident=str(rng.getrandbits(72))
                    fields[ident]=[encoding[w] for w in content]
                    ids.append(ident)
                entry.append(dict(leaf=r["leaf"],printed=r["printed"],desc=ids[0],remedy=ids[1]))
                scans["existing_page"]+=int(any((SOURCE/f).exists() for f in (
                    f"gerard_flower_n{r['leaf']}.jpg",f"gerard_getty_leaf{r['leaf']}.jpg")))
            key.append(dict(book=book,entries=entry))
    hashes=dict(opaque=save("opaque_passages.json",fields),custody=save("joins.json",key))
    result=dict(counts=counts,source_books={b:len(v) for b,v in pool.items()},
                disjoint_chapter_pairs=len(key),paired_chapters=2*len(key),
                existing_unexposed_paired_scans=scans["existing_page"],denied_title_tokens=len(deny),digests=hashes)
    save("counts.json",result)
    print(result)


if __name__=="__main__":
    build()
