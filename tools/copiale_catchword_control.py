"""Historical development roster and bounded discovery offers, with no German input."""
from collections import Counter
import gzip
from hashlib import sha256
import json
import math
from pathlib import Path
import random
import statistics
import sys

INDEX=Path("results/E674/v1/SOURCE/source_alignment.jsonl.gz")
SOURCE=Path("data/raw/authentic_ciphers/LR080_delivery_v2/cipher_transcription/hop_0.body")
OUT=Path("results/preparation/20261203_copiale_catchword")


def freeze():
    content=INDEX.read_bytes()
    assert sha256(content).hexdigest()=="0e2d2e7c21b20377e8e64c11182295af5b360228af71c1054edcd8abf7db231c"
    # Event alignment contains roles, page fields and byte addresses, not word sequences.
    pairs=json.loads(gzip.decompress(content))["candidate_pairs"]
    bodies,marks={},[]
    for row in pairs:
        p=int(row["page_id"])
        if not 1<=p<=60:continue
        rec=dict(page=p,event=row["event_index"],interval=row["cipher_raw_byte_interval"],
                 fields=len(row["cipher_field_indices"]))
        if row["pair_role"]=="BODY_FORMAT_CORRESPONDENCE_CANDIDATE":
            bodies.setdefault(p,rec)
        elif row["pair_role"]=="CATCHWORD_FORMAT_CORRESPONDENCE_CANDIDATE":marks.append(rec)
    assert set(bodies)==set(range(1,61)) and len({r["page"] for r in marks})==len(marks)
    roster=[]
    for m in marks:
        n=m["page"]+1
        valid=n in bodies
        roster.append(dict(mark=m,opening=bodies.get(n),admitted=valid,
                           use=("discovery" if len(roster)<8 else "reserve") if valid else "next page outside frame"))
    return roster


def write(path,obj):
    raw=(json.dumps(obj,indent=2,sort_keys=True)+"\n").encode()
    if path.exists() and path.read_bytes()!=raw:raise ValueError("changed historical record")
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_bytes(raw)


def score(q,offer,mode):
    def prefix(s):
        return next((i for i,(a,b) in enumerate(zip(q,s)) if a!=b),min(len(q),len(s)))
    n=len(q)
    ranks={h:(int(prefix(s)==n) if mode=="full" else int(s[:1]==q[:1])) for h,s in offer.items()}
    top=[h for h in offer if ranks[h]==1]
    return top[0] if len(top)==1 else None, len(top),max((prefix(s) for s in offer.values()),default=0)


def run():
    frame=json.loads((OUT/"roster.json").read_bytes())
    if frame!=freeze():raise ValueError("roster differs")
    frame=[r for r in frame if r["use"]=="discovery"]
    def read(rec,is_mark):
        start,end=rec["interval"]
        with SOURCE.open("rb") as f:
            f.seek(start);raw=f.read(end-start)
        text=raw.decode("utf-8").strip()
        if is_mark:
            assert text.startswith("#") and not text.startswith("##")
            text=text[1:]
        else: assert text and not text.startswith("#")
        fields=text.split()
        assert len(fields)==rec["fields"]
        return fields
    queries=[read(r["mark"],True) for r in frame]
    starts=[read(r["opening"],False) for r in frame]
    # All matcher-visible candidates are truncated to the very same length.
    assert all(queries) and min(map(len,starts))>=max(map(len,queries))
    result=[]
    rng=random.Random(12032026)
    for i,q in enumerate(queries):
        n=len(q)
        # Frequency bins calculated on all discovery openings at this length, independent of the intended answer.
        freq=Counter(c for s in starts for c in s[:n])
        ordering=sorted(range(len(starts)),key=lambda j:(sum(freq[c] for c in starts[j][:n]),j))
        # One symmetric pool per stratum big enough for a 4-way absent offer (minimum five).
        # Median split would leave fewer than five opportunities in this eight-source
        # development allocation. Treat it as one stratum, and report its actual spread.
        groups=[ordering] if len(ordering)<10 else [ordering[:len(ordering)//2],ordering[len(ordering)//2:]]
        group=next(g for g in groups if i in g)
        wrong=[j for j in group if j!=i]
        wrong_q=next((queries[j] for j in sorted(wrong,key=lambda j:(j-i)%len(starts)) if len(queries[j])==n),None)
        fscore=[statistics.mean(math.log2(freq[c]) for c in s[:n]) for s in starts]
        matched=[j for j in group if abs(fscore[j]-fscore[i])<=1]
        r=dict(page=frame[i]["mark"]["page"],length=n,pool=len(group),
               exact_pool=sum(starts[j][:n]==q for j in group),
               first_pool=sum(starts[j][0]==q[0] for j in group),
               frequency_sensitivity=dict(size=len(matched),exact=sum(starts[j][:n]==q for j in matched)),
               true_prefix=next((k for k,(a,b) in enumerate(zip(q,starts[i])) if a!=b),n),
               symbol_frequency_sum_range=[min(sum(freq[c] for c in starts[j][:n]) for j in group),
                                           max(sum(freq[c] for c in starts[j][:n]) for j in group)])
        for present in (True,False):
            ids=rng.sample(wrong,3 if present else 4)+([i] if present else [])
            rng.shuffle(ids)
            sign_map={s:rng.getrandbits(120) for s in sorted(set(q).union(*[starts[j][:n] for j in ids],wrong_q or []))}
            view={rng.getrandbits(120):j for j in ids}
            candidates={h:[sign_map[c] for c in starts[j][:n]] for h,j in view.items()}
            trial={}
            for key,probe,mode in (("whole",q,"full"),("first_length",q,"first"),("wrong_equal_length",wrong_q,"full")):
                if probe is None:trial[key]={"status":"no equal-length wrong catchword"};continue
                call,matches,partial=score([sign_map[c] for c in probe],candidates,mode)
                trial[key]=dict(status="abstain" if call is None else "correct" if present and view[call]==i else "wrong",
                                matches=matches,longest_prefix=partial)
            r["present" if present else "absent"]=trial
        result.append(r)
    write(OUT/"discovery.json",result)


if __name__=="__main__":
    if sys.argv[1]=="freeze":write(OUT/"roster.json",freeze())
    elif sys.argv[1]=="score":run()
