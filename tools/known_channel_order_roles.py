"""Address-only roles. Export no lexical content, realized trial or evaluation grade."""
from collections import Counter, defaultdict
from hashlib import sha256
import gzip
import json
from pathlib import Path
import re

OUT=Path("results/preparation/phase1/known_channel_word_order")
PINS=json.loads(Path("data/metadata/E2306_source_identities.json").read_bytes())


def ordered(tag,ids,n):
    def rank(v):
        return sha256(json.dumps([tag,v],separators=(",",":")).encode()).digest()
    return sorted(ids,key=rank)[:n]


def bible(book):
    path=Path(f"results/E055/v1/Latin_{book}_tokens.jsonl.gz")
    assert sha256(path.read_bytes()).hexdigest()==PINS[path.as_posix()]
    with gzip.open(path,"rb") as f:
        for line in f:
            r=json.loads(line)
            assert r["role"]=="fit" and r["book"]==book
            yield r["verse_id"],r["tokens"][:16]


def practice():
    available=defaultdict(list)
    for book in ("GEN","EXO"):
        for ident,words in bible(book):
            if len(words)!=16 or not all(t["kind"]=="word" and t["eligible"] and
                    re.fullmatch("[a-z]+",t["outputs"]["LA_EXPANDED"]) for t in words):
                continue
            c=int(ident.split(".")[1])
            if book=="GEN":
                if c<=40:available["reference"].append(ident)
            else:
                tag=("target" if c<=12 else "threshold" if c<=20 else "absent" if c>=31 else
                     "present"+str((c-21)//2))
                available[tag].append(ident)
    n=min(256,len(available["reference"]),len(available["target"]))
    counts=dict(reference=n,target=n,threshold=48,absent=40,**{"present"+str(i):8 for i in range(5)})
    assert all(len(available[k])>=v for k,v in counts.items()) and n>=64
    return {k:ordered(k,available[k],v) for k,v in counts.items()},{k:len(v) for k,v in available.items()}


def external():
    usage=Path("results/E087/v1/paragraph_usage.jsonl.gz")
    assert sha256(usage.read_bytes()).hexdigest()==json.loads(Path("results/E087/v1/frozen.json").read_bytes())["hashes"][usage.as_posix()]
    pliny=defaultdict(list)
    with gzip.open(usage,"rb") as fp:
        for line in fp:
            r=json.loads(line)
            if r["language"]=="LA" and r["group"] in ("33","34","35"):
                assert r["usage"]=="fit"
                pliny[r["group"]].append(r["id"])
    # Count only pre-existing span eligibility booleans. No lexical field is used.
    locs=defaultdict(list)
    with gzip.open("results/E087/v1/LA/paragraph_spans.jsonl.gz","rb") as fp:
        for line in fp:
            r=json.loads(line)
            if r["group"] not in pliny:continue
            assert r["paragraph_id"] in pliny[r["group"]] and r["usage"]=="fit"
            flags=[s["eligible"] for s in r["spans"] if s["kind"]=="word"][:16]
            if len(flags)==16 and all(flags):
                locs["Pliny"+r["group"]].append(r["paragraph_id"])
    path=Path("results/preparation/20261123_ittb/train2/body.bin")
    assert sha256(path.read_bytes()).hexdigest()==PINS[path.as_posix()]
    documentation=Path("results/preparation/20261123_ittb/readme2/body.bin").read_bytes()
    assert b"SCG2: from `train` 105 to `train` 5657" in documentation
    counts=Counter()
    s=0
    with path.open("rb") as fp:
        for line in fp:
            if line.startswith(b"# sent_id = "):
                s=int(line.strip().split(b"train-s")[1])
            elif 105<=s<=5657 and line.startswith(b"# reference"):
                assert b"ittb-scg-" in line
            elif 105<=s<=5657 and line[:1].isdigit():
                fields=line.split(b"\t",4)
                if fields[0].isdigit() and fields[3]!=b"PUNCT":counts[s]+=1
    for s,n in counts.items():
        if n>=16:locs["ITTB"+("fit" if s<2000 else "present" if s<4000 else "absent")].append(s)
    return {k:dict(ceiling=len(v),addresses_sha256=sha256(json.dumps(v).encode()).hexdigest())
            for k,v in locs.items()}


if __name__=="__main__":
    ids,counts=practice()
    ext=external()
    print(counts,{k:len(v) for k,v in ids.items()},ext)
    for fname,data in (("practice_ids",ids),("capacity",dict(practice_available=counts,external=ext))):
        with (OUT/(fname+".json")).open("x",encoding="utf8") as out:
            json.dump(data,out,indent=2,sort_keys=True)
            out.write("\n")
