"""Gated one-shot collection for E2387. Only the pinned, receipted review can release it."""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import subprocess

from tools.terminal_sign_inputs_r02 import OUT,VIEWS,SOURCE,UNIT,connection,pages,read_page,sheet_number,native_edge
from tools.terminal_sign_preflight_r02 import FRAME_HASH,preflight
from tools.terminal_sign_release_r02 import released
from tools.terminal_sign_measure_r02 import bounds,specificity,support


def units(word):
    seq=tuple(UNIT.findall(word))
    if not seq or "".join(seq)!=word:
        raise ValueError("Invalid enrolled units")
    return seq


def run():
    released()
    frame_raw=(OUT/"frame.json").read_bytes()
    assert sha256(frame_raw).hexdigest()==FRAME_HASH
    f=json.loads(frame_raw)
    assert sha256(SOURCE.read_bytes()).hexdigest()==f["split_sha256"]
    checked=preflight()
    expected={"interior_tokens":14665,"left":3295,"right":3295,"unparseable":0,"substring_only_locator":0}
    if (checked["counts"]!=expected or checked["bound_page_witnesses"]!=328
            or checked["donor_sheet_count"]!={"IT":36,"ZL":35}):
        raise ValueError("Input check differs from frozen counts")
    dest=OUT/"producer_r02"
    dest.mkdir(exist_ok=False)
    roster=f["roster"]
    banks={w:defaultdict(set) for w in VIEWS}
    edges=defaultdict(dict)
    with connection() as db:
        for group,split,page in pages():
            sheet="/".join(map(str,sheet_number(page)))
            for w in VIEWS:
                recs,stamp=read_page(db,group,split,page,w)
                assert stamp==f["pages_sha256"][w+"/"+page]
                view=split+"/"+w
                for prev,r in zip([None]+recs,recs):
                    if r["locus_type"] not in ("P0","P1") or r["locus_id"]=="f111r.14":
                        continue
                    info=native_edge(r)
                    if split=="train" and info["words"]:
                        for word in info["words"][1:-1]:
                            banks[w][units(word)].add(sheet)
                    loc=f"{page}.{r['locus_number']}"
                    if loc in roster[view]:
                        assert prev and loc not in edges[view] and prev["locus_number"]+1==r["locus_number"]
                        edges[view][loc]=(sheet,units(native_edge(prev)["last"]),units(info["first"]))
    results={}
    events={}
    for view,locations in roster.items():
        split,w=view.split("/")
        bank=banks[w]
        assert edges[view].keys()==locations.keys()
        donor_sheets=set().union(*bank.values())
        assert len(donor_sheets)>1, "Missing outside-sheet dictionary; panel unresolved"
        observed={}
        for loc,wrongs in locations.items():
            page=loc.split(".")[0]
            sheet,left,right=edges[view][loc]
            alternatives={str(n):edges[view][f"{page}.{n}"][2] for n in wrongs}
            observed[loc]=dict(sheet=sheet,end=left[-1],removable=len(left)>1,
                actual=support(bank,sheet,left,right),
                wrong={n:support(bank,sheet,left,head) for n,head in alternatives.items()},
                equivalent=[n for n,head in alternatives.items() if head==right])
        events[view]=observed
        mobile={k:v for k,v in locations.items() if v}
        results[view]=dict(all=bounds(observed,locations),matched=bounds(observed,mobile),
                           specificity=specificity({w:observed},mobile),donor_sheet_count=len(donor_sheets))
    for split,joint in f["joint"].items():
        pair={w:events[split+"/"+w] for w in VIEWS}
        results[split+"/joint"]=dict(specificity=specificity(pair,joint,primary=(split=="validation")),
                                     bounds={w:bounds(e,joint) for w,e in pair.items()})
    for name,obj in (("events",events),("results",results)):
        (dest/(name+".json")).write_text(json.dumps(obj,sort_keys=True,indent=1)+"\n",encoding="utf8")


if __name__=="__main__":
    run()
