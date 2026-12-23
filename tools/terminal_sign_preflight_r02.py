"""Verify frozen inputs and count parse failures, without joining fragments or building stocks."""
from collections import Counter,defaultdict
from hashlib import sha256
import json

from tools.terminal_sign_inputs_r02 import OUT, SOURCE, UNIT, VIEWS, connection, native_edge, pages, read_page, sheet_number

FRAME_HASH="5a9c1f04b91545930c3d032d366c8d37d37b7604c97078f08e44d5194f428ac4"


def preflight():
    raw=(OUT/"frame.json").read_bytes()
    if sha256(raw).hexdigest()!=FRAME_HASH:
        raise ValueError("Changed frame")
    frame=json.loads(raw)
    if sha256(SOURCE.read_bytes()).hexdigest()!=frame["split_sha256"]:
        raise ValueError("Changed original split")
    counts=Counter()
    donor_sheets=defaultdict(set)
    seen=set()
    def check(s,kind):
        counts[kind]+=1
        if not s or "".join(UNIT.findall(s))!=s:
            counts["unparseable"]+=1
    with connection() as db:
        for group,split,page in pages():
            for w in VIEWS:
                recs,stamp=read_page(db,group,split,page,w)
                key=w+"/"+page
                if stamp!=frame["pages_sha256"][key] or key in seen:
                    raise ValueError("Unverified input")
                seen.add(key)
                view=split+"/"+w
                for prev,r in zip([None]+recs,recs):
                    if r["locus_type"] not in ("P0","P1") or r["locus_id"]=="f111r.14":
                        continue
                    if r["locator"] in "@+*" and r["locator"] not in {"@","+","*"}:
                        counts["substring_only_locator"]+=1
                    info=native_edge(r)
                    if split=="train" and info["words"]:
                        for word in info["words"][1:-1]:
                            check(word,"interior_tokens")
                            donor_sheets[w].add(sheet_number(page))
                    if f"{page}.{r['locus_number']}" in frame["roster"][view]:
                        if prev is None or prev["locus_number"]+1!=r["locus_number"]:
                            raise ValueError("Unresolved physical predecessor")
                        check(native_edge(prev)["last"],"left")
                        check(info["first"],"right")
    if seen!=set(frame["pages_sha256"]):
        raise ValueError("Missing page input")
    return dict(counts={k:counts[k] for k in ("interior_tokens","left","right","unparseable","substring_only_locator")},
                donor_sheet_count={w:len(donor_sheets[w]) for w in VIEWS},bound_page_witnesses=len(seen))


if __name__=="__main__":
    print(json.dumps(preflight(),indent=2))
